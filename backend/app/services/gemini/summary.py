"""
Step 6: generates the human-readable citizen + authority summaries, and the AI Reasoning
trace shown in the "AI Workflow Transparency" panel on the issue detail screen.
"""
import json

from app.schemas.issue import (
    AIReasoningTrace,
    AISummaries,
    ClassificationResult,
    CommunityImpactScore,
    DuplicateCheckResult,
)
from app.services.gemini.client import get_text_model

_PROMPT_TEMPLATE = """Given the structured civic issue analysis below, produce ONLY a JSON object:

{{
  "citizen_summary": "1-2 plain-language sentences a citizen would understand",
  "authority_summary": "1-2 precise sentences for a municipal engineer, including actionable detail",
  "reasoning_observations": ["short checklist-style observation strings, 3-6 items"],
  "decision_notes": "one sentence tying the observations to the severity/department decision"
}}

Category: {category}
Severity: {severity}
Observed factors: {factors}
Impact overall score: {impact}
School nearby: {school}
Hospital nearby: {hospital}
Duplicate reports found: {dup_count}
Routed department: {department}"""


async def generate_summaries_and_reasoning(
    classification: ClassificationResult,
    impact: CommunityImpactScore,
    duplicates: DuplicateCheckResult,
    department: str,
) -> tuple[AISummaries, AIReasoningTrace]:
    model = get_text_model()
    prompt = _PROMPT_TEMPLATE.format(
        category=classification.category.value,
        severity=classification.severity.value,
        factors=", ".join(classification.observed_factors) or "none",
        impact=impact.overall_score,
        school=impact.school_nearby,
        hospital=impact.hospital_nearby,
        dup_count=len(duplicates.candidates),
        department=department,
    )
    response = await model.generate_content_async(prompt)
    cleaned = response.text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    payload = json.loads(cleaned)

    summaries = AISummaries(
        citizen_summary=payload["citizen_summary"],
        authority_summary=payload["authority_summary"],
    )
    reasoning = AIReasoningTrace(
        observations=payload["reasoning_observations"],
        department_routed_to=department,
        decision_notes=payload["decision_notes"],
    )
    return summaries, reasoning
