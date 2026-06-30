"""
Step 7 (on-demand, not part of the auto-pipeline): generates shareable complaint artifacts —
formal complaint letter, email draft, social post, WhatsApp message.
"""
import json

from app.schemas.issue import GeneratedComplaint
from app.services.gemini.client import get_text_model

_PROMPT_TEMPLATE = """Generate civic complaint communications for the issue below. Respond with
ONLY a JSON object matching:

{{
  "formal_complaint": "a formal written complaint addressed to {department}, 3-4 sentences,
                        professional tone, includes location and category",
  "email_draft": "a complete email including a Subject: line, ready to send to the department",
  "social_post": "a concise public social-media post (under 280 characters) tagging the issue,
                   suitable for X/Twitter, civic and factual tone, no hashtag spam",
  "whatsapp_message": "a short informal message a citizen could forward to a community group"
}}

Category: {category}
Severity: {severity}
Description: {description}
Location (lat,lng): {lat}, {lng}
Department: {department}"""


async def generate_complaint(
    category: str,
    severity: str,
    description: str,
    lat: float,
    lng: float,
    department: str,
) -> GeneratedComplaint:
    model = get_text_model()
    prompt = _PROMPT_TEMPLATE.format(
        category=category,
        severity=severity,
        description=description,
        lat=lat,
        lng=lng,
        department=department,
    )
    response = await model.generate_content_async(prompt)
    cleaned = response.text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    payload = json.loads(cleaned)
    return GeneratedComplaint.model_validate(payload)
