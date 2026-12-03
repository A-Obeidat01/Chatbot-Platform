from decimal import Decimal, InvalidOperation, ROUND_CEILING


CATEGORIES = ["الإيجار", "الأكل", "المواصلات", "الطلعات", "مصاريف ثانية"]


def read_amount(text):
    try:
        amount = Decimal(text.strip().replace("٫", "."))
    except InvalidOperation:
        return None

    if amount.is_finite() and amount >= 0:
        return amount
    return None


def budget_summary(state):
    total = sum(Decimal(value) for value in state["expenses"].values())
    balance = Decimal(state["income"]) - total

    if balance > 0:
        result = f"بضلّ معك {balance} دينار بالشهر."
    elif balance < 0:
        result = f"عندك عجز شهري بقيمة {abs(balance)} دينار."
    else:
        result = "دخلك بغطّي مصاريفك بالضبط."

    return f"مجموع مصاريفك {total} دينار. {result}", balance


def savings_plan(state, balance):
    goal = Decimal(state["goal"])
    months = state["months"]
    target = goal / months
    lines = [f"هدفك {goal} دينار خلال {months} أشهر."]

    if balance * months >= goal:
        lines.append(f"بتقدر توصل بالموعد إذا وفّرت حوالي {target:.3f} دينار بالشهر.")
    else:
        gap = target - balance
        lines.append(f"حتى توصل بالموعد، بدك تحسّن ميزانيتك بحوالي {gap:.3f} دينار بالشهر.")

    if balance > 0:
        needed = (goal / balance).to_integral_value(rounding=ROUND_CEILING)
        lines.append(f"إذا وفّرت كامل الفائض، بتوصل لهدفك خلال {needed} شهر.")

    return "\n".join(lines)


def edit_menu(state):
    lines = ["أي مصروف بدك تجرّب تغيّره؟"]
    for index, category in enumerate(CATEGORIES, start=1):
        lines.append(f"{index}. {category} ({state['expenses'][category]} دينار)")
    lines.append("0. إنهاء")
    return "\n".join(lines)


def review_plan(state):
    summary, balance = budget_summary(state)
    reply = "\n\n".join([summary, savings_plan(state, balance), edit_menu(state)])
    return reply, {**state, "stage": "choose_category"}


def finance_reply(message="", state=None):
    if state is None:
        state = {"stage": "income", "expenses": {}}

    stage = state["stage"]
    answer = message.strip()

    if stage == "done":
        return "خلصنا حساب الميزانية.", state

    if stage == "months":
        if not answer.isdecimal() or int(answer) == 0:
            return "خلال كم شهر بدك توصل لهدفك؟ اكتب عدد صحيح أكبر من صفر.", state
        return review_plan({**state, "months": int(answer)})

    if stage == "choose_category":
        if not answer.isdecimal() or int(answer) > len(CATEGORIES):
            return edit_menu(state), state

        choice = int(answer)
        if choice == 0:
            return "خلصنا حساب الميزانية.", {**state, "stage": "done"}

        category = CATEGORIES[choice - 1]
        current = state["expenses"][category]
        return (
            f"مصروف {category} حاليًا {current} دينار. كم بدك تجرّب بدلهم؟",
            {**state, "stage": "edit_amount", "category": category},
        )

    if stage == "income":
        question = "كم دخلك الشهري بالدينار؟"
    elif stage == "expenses":
        category = CATEGORIES[len(state["expenses"])]
        question = f"كم بتصرف بالشهر على {category}؟"
    elif stage == "edit_amount":
        question = f"كم المبلغ الجديد لبند {state['category']}؟"
    else:
        question = "كم دينار هدفك توفّر؟ إذا ما عندك هدف اكتب 0."

    if not answer:
        return question, state

    amount = read_amount(answer)
    if amount is None:
        return f"اكتب صفر أو مبلغ موجب، مثل 12.5. {question}", state

    if stage == "income":
        return f"كم بتصرف بالشهر على {CATEGORIES[0]}؟", {
            **state, "stage": "expenses", "income": str(amount)
        }

    if stage == "goal":
        if amount == 0:
            return "تمام، خلصنا حساب ميزانيتك.", {**state, "stage": "done"}
        return "خلال كم شهر بدك توصل لهدفك؟", {
            **state, "stage": "months", "goal": str(amount)
        }

    if stage == "edit_amount":
        category = state["category"]
        expenses = {**state["expenses"], category: str(amount)}
        return review_plan({**state, "expenses": expenses})

    expenses = {**state["expenses"], category: str(amount)}
    state = {**state, "expenses": expenses}

    if len(expenses) < len(CATEGORIES):
        next_category = CATEGORIES[len(expenses)]
        return f"كم بتصرف بالشهر على {next_category}؟", state

    summary, _ = budget_summary(state)
    return (
        f"{summary}\nكم دينار هدفك توفّر؟ إذا ما عندك هدف اكتب 0.",
        {**state, "stage": "goal"},
    )


if __name__ == "__main__":
    reply, state = finance_reply()
    print(reply)

    while state["stage"] != "done":
        reply, state = finance_reply(input("جوابك: "), state)
        print(reply)