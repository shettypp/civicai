"""
Generates text embeddings for issue descriptions, used by duplicate.py for semantic similarity.
"""
import google.generativeai as genai

from app.services.gemini.client import get_embedding_model_name


async def embed_text(text: str) -> list[float]:
    result = genai.embed_content(
        model=f"models/{get_embedding_model_name()}",
        content=text,
        task_type="semantic_similarity",
    )
    return result["embedding"]
