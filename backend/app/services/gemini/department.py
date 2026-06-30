"""
Step 4: maps a classified issue to the responsible municipal department.
Deterministic lookup table — no AI call needed, keeps this step fast and free.
"""
from app.schemas.issue import IssueCategory

_DEPARTMENT_MAP: dict[IssueCategory, str] = {
    IssueCategory.POTHOLE: "Road Maintenance",
    IssueCategory.WATER_LEAKAGE: "Water Supply & Sewerage Board",
    IssueCategory.GARBAGE_DUMPING: "Solid Waste Management",
    IssueCategory.BROKEN_STREETLIGHT: "Electrical & Street Lighting",
    IssueCategory.DAMAGED_INFRASTRUCTURE: "Public Works Department",
    IssueCategory.TRAFFIC_SIGNAL: "Traffic Police & Signal Control",
    IssueCategory.ROAD_BLOCK: "Road Maintenance",
    IssueCategory.OPEN_MANHOLE: "Water Supply & Sewerage Board",
    IssueCategory.DRAINAGE: "Stormwater Drainage Department",
    IssueCategory.OTHER: "General Grievance Cell",
}


def route_department(category: IssueCategory) -> str:
    return _DEPARTMENT_MAP.get(category, "General Grievance Cell")
