from pydantic import BaseModel


class CategoryBreakdown(BaseModel):
    category: str
    count: int


class WardTrend(BaseModel):
    ward_id: str
    ward_name: str
    issue_count: int
    change_pct: float
    ai_insight: str | None = None


class AnalyticsSummary(BaseModel):
    total_issues: int
    resolved_issues: int
    pending_issues: int
    in_progress_issues: int
    avg_resolution_days: float
    category_breakdown: list[CategoryBreakdown]
    ward_trends: list[WardTrend]
    hotspots: list[dict]  # [{lat, lng, weight}]
