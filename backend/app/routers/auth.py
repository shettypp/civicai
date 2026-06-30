"""
auth.py — profile sync after Firebase Auth sign-in. Firebase handles the actual sign-in flow
client-side; this endpoint ensures a corresponding Firestore `users` document exists.
"""
from datetime import datetime, timezone

from fastapi import APIRouter, Depends

from app.core.firebase_init import get_firestore_client
from app.core.security import AuthenticatedUser, get_current_user
from app.schemas.user import UserProfileSyncRequest

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/sync-profile")
async def sync_profile(payload: UserProfileSyncRequest, user: AuthenticatedUser = Depends(get_current_user)):
    db = get_firestore_client()
    doc_ref = db.collection("users").document(user.uid)
    snap = doc_ref.get()

    if not snap.exists:
        doc_ref.set(
            {
                "uid": user.uid,
                "name": payload.name,
                "email": user.email,
                "role": "citizen",
                "community_id": payload.community_id,
                "civic_score": 0,
                "created_at": datetime.now(timezone.utc),
            }
        )
    else:
        doc_ref.update({"name": payload.name, "community_id": payload.community_id})

    return {"status": "synced", "uid": user.uid}
