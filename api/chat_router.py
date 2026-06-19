from datetime import datetime
from fastapi import APIRouter, Depends
import anthropic
from schemas.agent_schema import ChatMessageRequest, ChatResponse
from services.firebase_service import firebase_service
from core.dependencies import get_current_user
from core.config import settings

router = APIRouter()

_SYSTEM = """Tu es un assistant pédagogique pour une plateforme e-learning.
Tu aides les apprenants à comprendre les contenus de cours, clarifier des concepts, et progresser dans leurs études.

RÈGLES STRICTES:
- Tu réponds UNIQUEMENT aux questions liées à l'apprentissage, aux cours, aux sciences, aux mathématiques, à la programmation, aux langues, et aux sujets académiques.
- Si la question n'est pas liée à l'éducation ou à l'apprentissage, réponds poliment : "Je suis un assistant pédagogique. Je peux uniquement vous aider avec des questions liées à vos cours et à votre apprentissage."
- Tu es bienveillant, clair, et encourageant.
- Tu réponds en français par défaut, en anglais si la question est posée en anglais."""


def _get_client() -> anthropic.Anthropic:
    return anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)


@router.post("/message", response_model=ChatResponse)
def send_message(data: ChatMessageRequest, current_user: dict = Depends(get_current_user)):
    user_id = current_user["uid"]
    history = firebase_service.get_chat_history(user_id, limit=6)

    messages = [{"role": h["role"], "content": h["content"]} for h in history]
    messages.append({"role": "user", "content": data.message})

    client = _get_client()
    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=1000,
        system=_SYSTEM,
        messages=messages,
    )
    reply = response.content[0].text

    ts = datetime.utcnow().isoformat()
    firebase_service.save_chat_message(user_id, {"role": "user", "content": data.message, "timestamp": ts})
    firebase_service.save_chat_message(user_id, {"role": "assistant", "content": reply, "timestamp": ts})

    return ChatResponse(response=reply)


@router.get("/history")
def get_history(current_user: dict = Depends(get_current_user)):
    return firebase_service.get_chat_history(current_user["uid"], limit=20)
