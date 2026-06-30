"""
Step 1 of the CivicAI Agent pipeline: image/video classification via Gemini Vision.
"""
import json

import httpx

from app.schemas.issue import ClassificationResult
from app.services.gemini.client import get_vision_model

_PROMPT = """You are a civic infrastructure inspector AI. Analyze the attached image of a reported
civic issue and respond with ONLY a JSON object (no markdown, no preamble) matching this schema:

{
  "category": one of ["pothole","water_leakage","garbage_dumping","broken_streetlight",
                       "damaged_infrastructure","traffic_signal","road_block","open_manhole",
                       "drainage","other"],
  "severity": one of ["low","medium","high","critical"],
  "confidence": float between 0 and 1 representing your confidence in the category,
  "observed_factors": array of short strings describing what you visually observed
                       (e.g. "road depression", "standing water", "vehicle lane occupied"),
  "description_draft": a one-sentence plain-language description of the issue
}

Base severity on real-world risk: size/depth, water presence, structural damage, and whether
the issue blocks a traffic lane or pedestrian path. Be conservative with confidence — only use
above 0.9 when the image is unambiguous."""


async def classify_image(image_bytes: bytes, mime_type: str) -> ClassificationResult:
    model = get_vision_model()
    response = await model.generate_content_async(
        [
            {"mime_type": mime_type, "data": image_bytes},
            _PROMPT,
        ]
    )
    cleaned = response.text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    payload = json.loads(cleaned)
    return ClassificationResult.model_validate(payload)


async def fetch_image_bytes(url: str) -> tuple[bytes, str]:
    async with httpx.AsyncClient() as client:
        resp = await client.get(url, timeout=15.0)
        resp.raise_for_status()
        content_type = resp.headers.get("content-type", "image/jpeg")
        return resp.content, content_type
