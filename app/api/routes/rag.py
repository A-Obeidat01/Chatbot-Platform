import requests
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from app.services.rag_qa_service import answer_question


router = APIRouter()


class RagRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    message: str = Field(min_length=1)


@router.post("/chat")
def rag_chat(request: RagRequest):
    try:
        reply = answer_question(request.message)
    except requests.Timeout as error:
        raise HTTPException(504, "انتهت مهلة انتظار Ollama.") from error
    except requests.RequestException as error:
        raise HTTPException(502, "تعذّر إكمال الطلب عبر Ollama.") from error
    except (ValueError, KeyError) as error:
        raise HTTPException(502, "تعذّرت قراءة جواب بوت الشركة.") from error

    return {"reply": reply}