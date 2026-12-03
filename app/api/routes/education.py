from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.services.education_service import education_reply


router = APIRouter()


class ChooseTableState(BaseModel):
    stage: Literal["choose_table"]


class RoundState(BaseModel):
    stage: Literal["practice", "done"]
    table: Literal[5, 6]
    number: int = Field(ge=1, le=12)
    score: int = Field(ge=0, le=12)
    first_try: bool


class EducationRequest(BaseModel):
    message: str = ""
    state: ChooseTableState | RoundState | None = None


@router.post("/chat")
def chat(request: EducationRequest):
    state = request.state.model_dump() if request.state else None
    reply, next_state = education_reply(request.message, state)
    return {"reply": reply, "state": next_state}