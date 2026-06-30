"""
Security dependencies for FastAPI routes:
- get_current_user: verifies the Firebase ID token from the Authorization header
- require_role: factory that restricts a route to specific user roles
"""
from fastapi import Depends, HTTPException, Request, status
from firebase_admin import auth as firebase_auth

from app.core.firebase_init import get_firestore_client


class AuthenticatedUser:
    def __init__(self, uid: str, email: str | None, role: str):
        self.uid = uid
        self.email = email
        self.role = role


async def get_current_user(request: Request) -> AuthenticatedUser:
    auth_header = request.headers.get("Authorization", "")
    if not auth_header.startswith("Bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing bearer token")

    id_token = auth_header.removeprefix("Bearer ").strip()
    try:
        decoded = firebase_auth.verify_id_token(id_token)
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token") from exc

    uid = decoded["uid"]
    email = decoded.get("email")

    db = get_firestore_client()
    user_doc = db.collection("users").document(uid).get()
    role = user_doc.to_dict().get("role", "citizen") if user_doc.exists else "citizen"

    return AuthenticatedUser(uid=uid, email=email, role=role)


def require_role(*allowed_roles: str):
    async def _checker(user: AuthenticatedUser = Depends(get_current_user)) -> AuthenticatedUser:
        if user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Requires one of roles: {allowed_roles}",
            )
        return user

    return _checker
