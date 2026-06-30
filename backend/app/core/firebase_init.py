"""
Initializes the Firebase Admin SDK once at process startup.
Provides shared Firestore client and Storage bucket handles used across services.
"""
import firebase_admin
from firebase_admin import credentials, firestore, storage

from app.core.config import get_settings

_settings = get_settings()
_app: firebase_admin.App | None = None


def init_firebase() -> firebase_admin.App:
    global _app
    if _app is not None:
        return _app

    if _settings.FIREBASE_CREDENTIALS_JSON:
        cred = credentials.Certificate(_settings.FIREBASE_CREDENTIALS_JSON)
        _app = firebase_admin.initialize_app(
            cred,
            {"storageBucket": _settings.FIREBASE_STORAGE_BUCKET},
        )
    else:
        # On Cloud Run, Application Default Credentials are used automatically.
        _app = firebase_admin.initialize_app(
            options={"storageBucket": _settings.FIREBASE_STORAGE_BUCKET}
        )
    return _app


def get_firestore_client():
    init_firebase()
    return firestore.client()


def get_storage_bucket():
    init_firebase()
    return storage.bucket()
