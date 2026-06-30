"""
issues.py — core issue lifecycle endpoints: create (triggers the AI agent pipeline),
list/filter, status update, confirm (crowd-validation / duplicate upvote).
"""
from fastapi import APIRouter, Depends, HTTPException, status

from app.core.config import get_settings
from app.core.security import AuthenticatedUser, get_current_user, require_role
from app.schemas.issue import (
    IssueCategoryConfirmation,
    IssueCreateRequest,
    IssueStatusUpdateRequest,
)
from app.services import agent_service, firestore_service
from app.services.gemini import vision as vision_step

router = APIRouter(prefix="/issues", tags=["issues"])
_settings = get_settings()


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_issue(payload: IssueCreateRequest, user: AuthenticatedUser = Depends(get_current_user)):
    # 1. Create a draft doc immediately so the UI gets an ID to poll/subscribe to
    issue_id = await firestore_service.create_issue_draft(
        reporter_id=user.uid,
        payload={
            "geo": firestore_service.geo_to_geopoint(payload.geo),
            "media_urls": payload.media_urls,
            "ward_id": payload.ward_id,
            "community_id": payload.community_id,
            "category": "pending_analysis",
            "severity": "medium",
            "ai_summary": None,
            "impact_score": None,
            "repair_estimate": None,
            "duplicate_of": None,
            "ai_reasoning": None,
            "priority_score": 0.0,
            "confidence": 0.0,
            "needs_user_confirmation": False,
            "description": payload.description,
        },
    )

    # 2. Fetch the primary image and run the full agent pipeline synchronously.
    #    (For hackathon scope this is a direct await; production would offload to a task queue.)
    image_bytes, mime_type = await vision_step.fetch_image_bytes(payload.media_urls[0])
    pipeline_result = await agent_service.run_agent_pipeline(
        issue_id=issue_id,
        image_bytes=image_bytes,
        mime_type=mime_type,
        geo=payload.geo,
        user_description=payload.description,
        confidence_threshold=_settings.CLASSIFICATION_CONFIDENCE_THRESHOLD,
    )

    await firestore_service.update_issue(issue_id, pipeline_result)
    await firestore_service.write_audit_log(user.uid, "issue_created", issue_id, {"category": pipeline_result["category"]})

    final_issue = await firestore_service.get_issue(issue_id)
    return final_issue


@router.get("")
async def list_issues(
    lat: float | None = None,
    lng: float | None = None,
    radius: float | None = None,
    category: str | None = None,
    status_filter: str | None = None,
    user: AuthenticatedUser = Depends(get_current_user),
):
    # Filtering implementation lives in firestore_service for the full feature build;
    # scaffold returns the contract shape so frontend can be built against it now.
    raise HTTPException(status_code=501, detail="Implemented in feature milestone: issue listing")


@router.get("/{issue_id}")
async def get_issue(issue_id: str, user: AuthenticatedUser = Depends(get_current_user)):
    issue = await firestore_service.get_issue(issue_id)
    if not issue:
        raise HTTPException(status_code=404, detail="Issue not found")
    return issue


@router.patch("/{issue_id}/status")
async def update_status(
    issue_id: str,
    payload: IssueStatusUpdateRequest,
    user: AuthenticatedUser = Depends(require_role("authority", "admin")),
):
    issue = await firestore_service.get_issue(issue_id)
    if not issue:
        raise HTTPException(status_code=404, detail="Issue not found")

    update_fields = {"status": payload.status.value}
    if payload.note:
        update_fields["status_note"] = payload.note
    if payload.proof_media_url:
        update_fields["resolution_proof_url"] = payload.proof_media_url
    if payload.status.value == "resolved":
        from datetime import datetime, timezone
        update_fields["resolved_at"] = datetime.now(timezone.utc)

    await firestore_service.update_issue(issue_id, update_fields)
    await firestore_service.write_notification(
        user_id=issue["reporter_id"],
        title="Your report status changed",
        body=f"Status updated to {payload.status.value.replace('_', ' ').title()}",
        issue_id=issue_id,
    )
    await firestore_service.write_audit_log(user.uid, "status_updated", issue_id, update_fields)

    return await firestore_service.get_issue(issue_id)


@router.post("/{issue_id}/confirm")
async def confirm_issue(issue_id: str, user: AuthenticatedUser = Depends(get_current_user)):
    """Crowd-validation: citizen confirms an existing issue instead of filing a duplicate."""
    issue = await firestore_service.get_issue(issue_id)
    if not issue:
        raise HTTPException(status_code=404, detail="Issue not found")

    new_count = issue.get("confirm_count", 0) + 1
    await firestore_service.update_issue(issue_id, {"confirm_count": new_count})
    return {"issue_id": issue_id, "confirm_count": new_count}


@router.post("/{issue_id}/confirm-category")
async def confirm_category(
    payload: IssueCategoryConfirmation, user: AuthenticatedUser = Depends(get_current_user)
):
    """Used when AI confidence was below threshold and the citizen corrects/confirms the category."""
    await firestore_service.update_issue(
        payload.issue_id,
        {"category": payload.confirmed_category.value, "needs_user_confirmation": False},
    )
    return await firestore_service.get_issue(payload.issue_id)
