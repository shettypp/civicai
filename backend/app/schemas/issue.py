"""
Pydantic schemas for issues and all AI-pipeline outputs.
These are the validated contracts between Gemini outputs and the rest of the system —
every Gemini response is parsed into one of these models, never trusted as raw JSON.
"""
from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class IssueCategory(str, Enum):
    POTHOLE = "pothole"
    WATER_LEAKAGE = "water_leakage"
    GARBAGE_DUMPING = "garbage_dumping"
    BROKEN_STREETLIGHT = "broken_streetlight"
    DAMAGED_INFRASTRUCTURE = "damaged_infrastructure"
    TRAFFIC_SIGNAL = "traffic_signal"
    ROAD_BLOCK = "road_block"
    OPEN_MANHOLE = "open_manhole"
    DRAINAGE = "drainage"
    OTHER = "other"


class Severity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class IssueStatus(str, Enum):
    REPORTED = "reported"
    ACKNOWLEDGED = "acknowledged"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    DUPLICATE_MERGED = "duplicate_merged"


class GeoPointModel(BaseModel):
    lat: float
    lng: float


class ClassificationResult(BaseModel):
    """Output of Gemini Vision step."""
    category: IssueCategory
    severity: Severity
    confidence: float = Field(ge=0.0, le=1.0)
    observed_factors: list[str] = Field(default_factory=list)
    description_draft: str


class CommunityImpactScore(BaseModel):
    road_safety: int = Field(ge=0, le=100)
    environmental_risk: int = Field(ge=0, le=100)
    traffic_impact: int = Field(ge=0, le=100)
    population_affected_estimate: int
    school_nearby: bool
    hospital_nearby: bool
    bus_stop_nearby: bool
    metro_nearby: bool
    highway_nearby: bool
    overall_score: int = Field(ge=0, le=100)


class RepairTimelineStage(BaseModel):
    day: int
    title: str
    description: str


class RepairEstimate(BaseModel):
    timeline: list[RepairTimelineStage]
    estimated_days: int
    estimated_cost_inr: int


class DuplicateCandidate(BaseModel):
    issue_id: str
    similarity_score: float
    distance_meters: float


class DuplicateCheckResult(BaseModel):
    is_duplicate: bool
    candidates: list[DuplicateCandidate] = Field(default_factory=list)


class GeneratedComplaint(BaseModel):
    formal_complaint: str
    email_draft: str
    social_post: str
    whatsapp_message: str


class AISummaries(BaseModel):
    citizen_summary: str
    authority_summary: str


class AIReasoningTrace(BaseModel):
    """Human-readable explanation of what the pipeline observed and decided — shown in the UI."""
    observations: list[str]
    department_routed_to: str
    decision_notes: str


# ---- Request / response payloads ----

class IssueCreateRequest(BaseModel):
    description: str | None = None
    geo: GeoPointModel
    media_urls: list[str] = Field(min_length=1)
    ward_id: str | None = None
    community_id: str | None = None


class IssueCategoryConfirmation(BaseModel):
    """Used when AI confidence < threshold and the citizen must confirm/correct the category."""
    issue_id: str
    confirmed_category: IssueCategory


class IssueResponse(BaseModel):
    id: str
    reporter_id: str
    category: IssueCategory
    severity: Severity
    status: IssueStatus
    description: str | None
    ai_summary: AISummaries | None
    geo: GeoPointModel
    media_urls: list[str]
    confidence: float
    needs_user_confirmation: bool
    impact_score: CommunityImpactScore | None
    repair_estimate: RepairEstimate | None
    duplicate_of: str | None
    confirm_count: int
    priority_score: float
    ai_reasoning: AIReasoningTrace | None
    created_at: datetime
    updated_at: datetime
    resolved_at: datetime | None


class IssueStatusUpdateRequest(BaseModel):
    status: IssueStatus
    note: str | None = None
    proof_media_url: str | None = None
