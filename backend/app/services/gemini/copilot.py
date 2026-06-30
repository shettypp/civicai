"""
The CivicAI Copilot — a conversational assistant grounded in the user's actual Firestore data
(their reports + nearby issues + ward analytics), not a generic chatbot. This is a lightweight
RAG: we fetch the relevant slice of Firestore based on simple intent detection, then hand it
to Gemini as context.
"""
import json

from app.services.gemini.client import get_text_model

_SYSTEM_PROMPT = """You are the CivicAI Copilot, a helpful assistant embedded in a civic issue
reporting app. Answer the user's question ONLY using the JSON context provided below. Be concise
(2-4 sentences), specific, and cite issue IDs or numbers where relevant. If the context doesn't
contain the answer, say so honestly rather than guessing.

Context:
{context}

User question: {question}

Respond with ONLY a JSON object: {{"answer": "your response text", "map_filter": null or a
short filter description like "category=pothole" if the user asked to see something on the map}}"""


async def ask_copilot(question: str, context: dict) -> dict:
    model = get_text_model()
    prompt = _SYSTEM_PROMPT.format(context=json.dumps(context, default=str), question=question)
    response = await model.generate_content_async(prompt)
    cleaned = response.text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    return json.loads(cleaned)
