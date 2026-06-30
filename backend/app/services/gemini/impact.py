"""
Step 3: Community Impact Score — Gemini infers risk dimensions from category + location context.
"""
import json

from app.schemas.issue import ClassificationResult, CommunityImpactScore, GeoPointModel
from app.services.gemini.client import get_text_model

_PROMPT_TEMPLATE = """You are assessing the community impact of a civic issue for municipal
prioritization. Respond with ONLY a JSON object matching this schema:

{{
  "road_safety": int 0-100,
  "environmental_risk": int 0-100,
  "traffic_impact": int 0-100,
  "population_affected_estimate": int (rough estimate of nearby residents/commuters affected),
  "school_nearby": bool,
  "hospital_nearby": bool,
  "bus_stop_nearby": bool,
  "metro_nearby": bool,
  "highway_nearby": bool,
  "overall_score": int 0-100 (weighted combination reflecting overall urgency)
}}

Issue category: {category}
Severity: {severity}
Observed factors: {factors}
Location (lat,lng): {lat}, {lng}
Nearby points of interest context: {poi_context}

Infer proximity flags reasonably from the POI context provided. If no POI context is given,
make a conservative estimate based on category and severity alone."""


async def compute_impact_score(
    classification: ClassificationResult,
    geo: GeoPointModel,
    poi_context: str = "not available",
) -> CommunityImpactScore:
    model = get_text_model()
    prompt = _PROMPT_TEMPLATE.format(
        category=classification.category.value,
        severity=classification.severity.value,
        factors=", ".join(classification.observed_factors) or "none reported",
        lat=geo.lat,
        lng=geo.lng,
        poi_context=poi_context,
    )
    response = await model.generate_content_async(prompt)
    cleaned = response.text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    payload = json.loads(cleaned)
    return CommunityImpactScore.model_validate(payload)
