"""
firestore_service.py — all direct Firestore reads/writes live here, so routers and the agent
never touch the Firestore SDK directly. Keeps query logic centralized and testable.
"""
from datetime import datetime, timezone
from typing import Any

from google.cloud.firestore_v1 import GeoPoint

from app.core.firebase_init import get_firestore_client
from app.schemas.issue import GeoPointModel

COLLECTION_ISSUES = "issues"
COLLECTION_USERS = "users"
COLLECTION_COMMENTS = "comments"
COLLECTION_VOTES = "votes"
COLLECTION_NOTIFICATIONS = "notifications"
COLLECTION_COMMUNITIES = "communities"
COLLECTION_AI_LOGS = "ai_logs"
COLLECTION_AUDIT_LOGS = "audit_logs"
COLLECTION_ANALYTICS = "analytics"
COLLECTION_DEPARTMENTS = "departments"


def _db():
    return get_firestore_client()


async def create_issue_draft(reporter_id: str, payload: dict) -> str:
    doc_ref = _db().collection(COLLECTION_ISSUES).document()
    doc_ref.set(
        {
            "reporter_id": reporter_id,
            "status": "reported",
            "confirm_count": 0,
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc),
            "resolved_at": None,
            **payload,
        }
    )
    return doc_ref.id


async def update_issue(issue_id: str, fields: dict) -> None:
    _db().collection(COLLECTION_ISSUES).document(issue_id).update(fields)


async def get_issue(issue_id: str) -> dict | None:
    snap = _db().collection(COLLECTION_ISSUES).document(issue_id).get()
    if not snap.exists:
        return None
    data = snap.to_dict()
    data["id"] = snap.id
    return data


async def get_open_issues_with_embeddings(near: GeoPointModel, limit: int = 200) -> list[dict]:
    """
    Returns open (non-resolved) issues with their embeddings for duplicate comparison.
    For hackathon scale this pulls a bounded recent set rather than a full geo-index query;
    production scale would use Firestore's geohash-based queries or a vector search extension.
    """
    query = (
        _db()
        .collection(COLLECTION_ISSUES)
        .where("status", "in", ["reported", "acknowledged", "in_progress"])
        .limit(limit)
    )
    results = []
    for doc in query.stream():
        data = doc.to_dict()
        if "embedding" not in data or "geo" not in data:
            continue
        results.append(
            {
                "id": doc.id,
                "geo": {"lat": data["geo"].latitude, "lng": data["geo"].longitude}
                if isinstance(data["geo"], GeoPoint)
                else data["geo"],
                "embedding": data["embedding"],
            }
        )
    return results


async def write_ai_log(issue_id: str, step: str, payload: dict) -> None:
    _db().collection(COLLECTION_AI_LOGS).document().set(
        {
            "issue_id": issue_id,
            "step": step,
            "payload": payload,
            "created_at": datetime.now(timezone.utc),
        }
    )


async def write_notification(user_id: str, title: str, body: str, issue_id: str | None = None) -> None:
    _db().collection(COLLECTION_NOTIFICATIONS).document().set(
        {
            "user_id": user_id,
            "title": title,
            "body": body,
            "issue_id": issue_id,
            "read": False,
            "created_at": datetime.now(timezone.utc),
        }
    )


async def write_audit_log(actor_id: str, action: str, target_id: str, details: dict) -> None:
    _db().collection(COLLECTION_AUDIT_LOGS).document().set(
        {
            "actor_id": actor_id,
            "action": action,
            "target_id": target_id,
            "details": details,
            "created_at": datetime.now(timezone.utc),
        }
    )


def geo_to_geopoint(geo: GeoPointModel) -> GeoPoint:
    return GeoPoint(geo.lat, geo.lng)
