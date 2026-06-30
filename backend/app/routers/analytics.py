"""
analytics.py — aggregate dashboards and ward-level AI insights.
Full aggregation logic (reading from precomputed `analytics` snapshots) is built in the
feature milestone; this scaffolds the endpoint contract the frontend dashboard is built against.
"""
from fastapi import APIRouter, Depends

from app.core.security import AuthenticatedUser, require_role
from app.schemas.analytics import AnalyticsSummary

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/summary", response_model=AnalyticsSummary)
async def get_summary(ward: str | None = None, user: AuthenticatedUser = Depends(require_role("authority", "admin"))):
    return AnalyticsSummary(
        total_issues=0,
        resolved_issues=0,
        pending_issues=0,
        in_progress_issues=0,
        avg_resolution_days=0.0,
        category_breakdown=[],
        ward_trends=[],
        hotspots=[],
    )
