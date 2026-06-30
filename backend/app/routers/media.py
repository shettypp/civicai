"""
media.py — handles photo/video upload to Firebase Storage prior to issue creation.
"""
from fastapi import APIRouter, Depends, UploadFile

from app.core.security import AuthenticatedUser, get_current_user
from app.services.storage_service import upload_media

router = APIRouter(prefix="/media", tags=["media"])


@router.post("/upload")
async def upload(file: UploadFile, user: AuthenticatedUser = Depends(get_current_user)):
    contents = await file.read()
    url = await upload_media(contents, file.content_type or "image/jpeg")
    return {"url": url}
