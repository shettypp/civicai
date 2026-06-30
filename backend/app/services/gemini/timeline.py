"""
Step 5: generates a repair workflow timeline and cost/time estimate.
"""
import json

from app.schemas.issue import ClassificationResult, CommunityImpactScore, RepairEstimate
from app.services.gemini.client import get_text_model

_PROMPT_TEMPLATE = """You are a municipal works estimator. Given the issue details below, produce
a realistic repair workflow. Respond with ONLY a JSON object matching:

{{
  "timeline": [
    {{"day": int, "title": short string, "description": one sentence}}
  ],
  "estimated_days": int,
  "estimated_cost_inr": int
}}

Typical stages are: Inspection, Work Order Issuance, Crew Assignment, Repair Execution,
Verification — but adapt stages/duration to the issue's category and severity.

Category: {category}
Severity: {severity}
Overall impact score: {impact}/100"""


async def estimate_repair(
    classification: ClassificationResult,
    impact: CommunityImpactScore,
) -> RepairEstimate:
    model = get_text_model()
    prompt = _PROMPT_TEMPLATE.format(
        category=classification.category.value,
        severity=classification.severity.value,
        impact=impact.overall_score,
    )
    response = await model.generate_content_async(prompt)
    cleaned = response.text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    payload = json.loads(cleaned)
    return RepairEstimate.model_validate(payload)
