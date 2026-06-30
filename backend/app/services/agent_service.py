"""
agent_service.py — The CivicAI Agent.

This is the orchestrator that turns a raw issue submission into a fully-analyzed,
routed, and explained civic issue. It runs as a defined multi-step plan (not a single
prompt), with independent steps parallelized where there's no data dependency, and every
intermediate result persisted to the `ai_logs` collection for transparency/audit.

Pipeline:
  1. classify_image            (Gemini Vision)
  2. embed_text                 (Gemini Embedding)      -- parallel with step 1's tail
  3. find_duplicates            (geo + cosine similarity, depends on 1+2)
  4. compute_impact_score       (Gemini text, depends on 1)   -- parallel with 5
  5. route_department           (deterministic, depends on 1)  -- parallel with 4
  6. estimate_repair            (Gemini text, depends on 4)
  7. generate_summaries_and_reasoning (Gemini text, depends on 4,5,3)
  8. compute_priority_score     (deterministic, depends on all above)
"""
import asyncio
from datetime import datetime, timezone

from app.schemas.issue import GeoPointModel
from app.services.gemini import department as department_step
from app.services.gemini import duplicate as duplicate_step
from app.services.gemini import embedding as embedding_step
from app.services.gemini import impact as impact_step
from app.services.gemini import summary as summary_step
from app.services.gemini import timeline as timeline_step
from app.services.gemini import vision as vision_step
from app.services.firestore_service import (
    get_open_issues_with_embeddings,
    write_ai_log,
)


def compute_priority_score(
    severity_weight: float,
    impact_overall: int,
    duplicate_count: int,
    population_affected: int,
    days_waiting: float,
    critical_infra_weight: float,
) -> float:
    """
    Priority Score = Severity × Community Impact × Duplicate Count × Population Density
                      × Time Waiting × Critical Infrastructure Weight

    Each factor is normalized to keep the final score in a readable 0-100-ish band rather
    than compounding multiplicatively into huge numbers.
    """
    duplicate_factor = 1 + min(duplicate_count, 10) * 0.15
    population_factor = 1 + min(population_affected / 500, 2.0)
    time_factor = 1 + min(days_waiting / 7, 2.0)

    raw = (
        severity_weight
        * (impact_overall / 100)
        * duplicate_factor
        * population_factor
        * time_factor
        * critical_infra_weight
    )
    return round(min(raw, 100.0), 2)


def _severity_weight(severity: str) -> float:
    return {"low": 25.0, "medium": 50.0, "high": 75.0, "critical": 95.0}.get(severity, 50.0)


def _critical_infra_weight(impact) -> float:
    weight = 1.0
    if impact.hospital_nearby:
        weight += 0.3
    if impact.school_nearby:
        weight += 0.25
    if impact.bus_stop_nearby:
        weight += 0.1
    if impact.metro_nearby:
        weight += 0.15
    if impact.highway_nearby:
        weight += 0.2
    return weight


async def run_agent_pipeline(
    issue_id: str,
    image_bytes: bytes,
    mime_type: str,
    geo: GeoPointModel,
    user_description: str | None,
    confidence_threshold: float,
) -> dict:
    """Returns a dict ready to merge into the Firestore issue document."""

    # Step 1: classify
    classification = await vision_step.classify_image(image_bytes, mime_type)
    await write_ai_log(issue_id, "classification", classification.model_dump())

    text_for_embedding = user_description or classification.description_draft

    # Step 2 + duplicate candidate fetch, run concurrently
    embedding_task = embedding_step.embed_text(text_for_embedding)
    open_issues_task = get_open_issues_with_embeddings(near=geo)
    new_embedding, open_issues = await asyncio.gather(embedding_task, open_issues_task)

    # Step 3: duplicates
    duplicates = await duplicate_step.find_duplicates(geo, new_embedding, open_issues)
    await write_ai_log(issue_id, "duplicate_check", duplicates.model_dump())

    needs_confirmation = classification.confidence < confidence_threshold

    # Steps 4 + 5 in parallel (impact score is a Gemini call, department routing is local)
    impact_task = impact_step.compute_impact_score(classification, geo)
    department = department_step.route_department(classification.category)
    impact = await impact_task
    await write_ai_log(issue_id, "impact_score", impact.model_dump())

    # Step 6: repair estimate
    repair = await timeline_step.estimate_repair(classification, impact)
    await write_ai_log(issue_id, "repair_estimate", repair.model_dump())

    # Step 7: summaries + reasoning trace
    summaries, reasoning = await summary_step.generate_summaries_and_reasoning(
        classification, impact, duplicates, department
    )
    await write_ai_log(issue_id, "summary_reasoning", {
        "summaries": summaries.model_dump(),
        "reasoning": reasoning.model_dump(),
    })

    # Step 8: priority score
    priority = compute_priority_score(
        severity_weight=_severity_weight(classification.severity.value),
        impact_overall=impact.overall_score,
        duplicate_count=len(duplicates.candidates),
        population_affected=impact.population_affected_estimate,
        days_waiting=0.0,  # fresh issue; recalculated periodically by a scheduled job
        critical_infra_weight=_critical_infra_weight(impact),
    )

    return {
        "category": classification.category.value,
        "severity": classification.severity.value,
        "confidence": classification.confidence,
        "needs_user_confirmation": needs_confirmation,
        "description": user_description or classification.description_draft,
        "ai_summary": summaries.model_dump(),
        "impact_score": impact.model_dump(),
        "repair_estimate": repair.model_dump(),
        "duplicate_of": duplicates.candidates[0].issue_id if duplicates.is_duplicate else None,
        "duplicate_candidates": [c.model_dump() for c in duplicates.candidates],
        "department": department,
        "priority_score": priority,
        "ai_reasoning": reasoning.model_dump(),
        "embedding": new_embedding,
        "updated_at": datetime.now(timezone.utc),
    }
