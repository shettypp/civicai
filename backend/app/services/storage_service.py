"""
storage_service.py — handles media upload to Firebase Storage and returns public URLs.
"""
import uuid

from app.core.firebase_init import get_storage_bucket


async def upload_media(file_bytes: bytes, content_type: str, folder: str = "issues") -> str:
    bucket = get_storage_bucket()
    ext = content_type.split("/")[-1]
    blob_name = f"{folder}/{uuid.uuid4().hex}.{ext}"
    blob = bucket.blob(blob_name)
    blob.upload_from_string(file_bytes, content_type=content_type)
    blob.make_public()
    return blob.public_url
