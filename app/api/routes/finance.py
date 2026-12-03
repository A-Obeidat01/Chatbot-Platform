from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel, Field, model_validator

from app.services.finance_service import CATEGORIES, finance_reply, read_amount


router = APIRouter()


class FinanceState(BaseModel):
    stage: Literal[
        "income", "expenses", "goal", "months",
        "choose_category", "edit_amount", "done"
    ]
    expenses: dict[str, str] = Field(default_factory=dict)
    income: str | None = None
    goal: str | None = None
    months: int | None = Field(default=None, gt=0)
    category: str | None = None

    @model_validator(mode="after")
    def validate_state(self):
        if self.stage == "done":
            return self

        count = len(self.expenses)
        if set(self.expenses) != set(CATEGORIES[:count]):
            raise ValueError("بنود المصاريف لازم تتبع ترتيب أسئلة البوت.")

        if any(read_amount(value) is None for value in self.expenses.values()):
            raise ValueError("قيمة المصروف لازم تكون صفر أو مبلغ موجب.")

        if self.stage == "income":
            if count:
                raise ValueError("مرحلة الدخل بتبدأ قبل إدخال المصاريف.")
            return self

        if self.income is None or read_amount(self.income) is None:
            raise ValueError("الدخل مطلوب في هاي المرحلة.")

        if self.stage == "expenses":
            if count >= len(CATEGORIES):
                raise ValueError("كل بنود المصاريف مدخلة بالفعل.")
            return self

        if count != len(CATEGORIES):
            raise ValueError("لازم تكتمل المصاريف قبل حساب الهدف.")

        if self.stage != "goal":
            goal = read_amount(self.goal) if self.goal is not None else None
            if goal is None or goal <= 0:
                raise ValueError("هدف الادخار لازم يكون أكبر من صفر.")

        if self.stage in ("choose_category", "edit_amount") and self.months is None:
            raise ValueError("عدد الأشهر مطلوب لتعديل الخطة.")

        if self.stage == "edit_amount" and self.category not in CATEGORIES:
            raise ValueError("اختار بند مصاريف موجود.")

        return self


class FinanceRequest(BaseModel):
    message: str = ""
    state: FinanceState | None = None


@router.post("/chat")
def chat(request: FinanceRequest):
    state = request.state.model_dump(exclude_none=True) if request.state else None
    reply, next_state = finance_reply(request.message, state)
    return {"reply": reply, "state": next_state}