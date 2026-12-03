from typing import Literal

import requests
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from app.services.llm_service import generate_reply

router = APIRouter()


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    message: str = Field(min_length=1)
    history: list[ChatMessage] = Field(default_factory=list)


class ChatResponse(BaseModel):
    reply: str
    history: list[ChatMessage]


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    history = [message.model_dump() for message in request.history]
    history.append({"role": "user", "content": request.message})

    try:
        reply = generate_reply(history)
    except requests.Timeout as error:
        raise HTTPException(504, "الموديل تأخّر بالرد.") from error
    except requests.ConnectionError as error:
        raise HTTPException(503, "تأكّد إنّ Ollama شغّال.") from error
    except requests.HTTPError as error:
        raise HTTPException(502, f"Ollama رجّع خطأ: {error.response.text}") from error

    if not reply:
        raise HTTPException(502, "الموديل رجّع جواب فاضي.")

    history.append({"role": "assistant", "content": reply})
    return {"reply": reply, "history": history}