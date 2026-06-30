"""
ai.py — on-demand AI endpoints not part of the auto-pipeline: complaint generation and copilot chat.
"""
from fastapi import APIRouter, Depends

from app.core.security import AuthenticatedUser, get_current_user
from app.services import firestore_service
from app.services.gemini import complaint_gen, copilot

router = APIRouter(prefix="/ai", tags=["ai"])


@router.post("/issues/{issue_id}/generate-complaint")
async def generate_complaint(issue_id: str, user: AuthenticatedUser = Depends(get_current_user)):
    issue = await firestore_service.get_issue(issue_id)
    if not issue:
        return {"error": "Issue not found"}

    geo = issue["geo"]
    lat = geo.latitude if hasattr(geo, "latitude") else geo["lat"]
    lng = geo.longitude if hasattr(geo, "longitude") else geo["lng"]

    result = await complaint_gen.generate_complaint(
        category=issue["category"],
        severity=issue["severity"],
        description=issue.get("description", ""),
        lat=lat,
        lng=lng,
        department=issue.get("department", "General Grievance Cell"),
    )
    return result.model_dump()


@router.post("/copilot")
async def copilot_chat(question: str, user: AuthenticatedUser = Depends(get_current_user)):
    # Context-gathering logic (pulling the user's issues + nearby issues + ward stats)
    # is built out in the feature milestone; scaffold wires the endpoint + response contract.
    context = {"user_id": user.uid, "note": "context assembly implemented in feature milestone"}
    return await copilot.ask_copilot(question, context)
