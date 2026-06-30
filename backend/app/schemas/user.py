from datetime import datetime
from enum import Enum

from pydantic import BaseModel, EmailStr


class UserRole(str, Enum):
    CITIZEN = "citizen"
    AUTHORITY = "authority"
    ADMIN = "admin"


class UserProfile(BaseModel):
    uid: str
    name: str
    email: EmailStr
    role: UserRole = UserRole.CITIZEN
    community_id: str | None = None
    ward_id: str | None = None
    civic_score: int = 0
    created_at: datetime


class UserProfileSyncRequest(BaseModel):
    name: str
    community_id: str | None = None


class CommunityType(str, Enum):
    RWA = "rwa"
    NGO = "ngo"
    WARD = "ward"


class Community(BaseModel):
    id: str
    name: str
    type: CommunityType
    member_ids: list[str] = []
    ward_id: str | None = None
