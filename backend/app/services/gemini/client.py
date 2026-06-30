"""
Shared Gemini client configuration used by every gemini/* sub-service.
"""
import google.generativeai as genai

from app.core.config import get_settings

_settings = get_settings()
genai.configure(api_key=_settings.GEMINI_API_KEY)


def get_vision_model():
    return genai.GenerativeModel(_settings.GEMINI_VISION_MODEL)


def get_text_model():
    return genai.GenerativeModel(_settings.GEMINI_TEXT_MODEL)


def get_embedding_model_name() -> str:
    return _settings.GEMINI_EMBEDDING_MODEL
