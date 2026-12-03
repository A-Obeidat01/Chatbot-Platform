def give_hint(table, number, guess):
    if number == 1:
        return "أي عدد مضروب بواحد بضلّ زي ما هو."

    previous = table * (number - 1)

    if guess == previous:
        return f"هاي إجابة السؤال السابق. زيد عليها {table} وجرّب."

    if number < 12 and guess == table * (number + 1):
        return f"هاي إجابة السؤال الجاي. انقص منها {table} وجرّب."

    return f"تذكّر إنّ {table} × {number - 1} = {previous}. كم بصير إذا زدنا {table}؟"


def education_reply(message="", state=None):
    if state is None:
        state = {"stage": "choose_table"}

    answer = message.strip()

    if state["stage"] == "done":
        return "خلصت الجولة! اختار جولة جديدة حتى نبدأ.", state

    if state["stage"] == "choose_table":
        if answer not in ("5", "٥", "6", "٦"):
            return "أي جدول بدك تتدرّب عليه؟ اختار ٥ أو ٦.", state

        table = int(answer)
        state = {
            "stage": "practice",
            "table": table,
            "number": 1,
            "score": 0,
            "first_try": True,
        }
        return f"يلا نبلّش! كم حاصل {table} × 1؟", state

    table = state["table"]
    number = state["number"]

    if not answer.isdecimal():
        return f"اكتب جوابك بالأرقام. كم حاصل {table} × {number}؟", state

    guess = int(answer)

    if guess != table * number:
        state = {**state, "first_try": False}
        return give_hint(table, number, guess), state

    score = state["score"] + int(state["first_try"])

    if number == 12:
        state = {**state, "stage": "done", "score": score}
        return f"صح! خلصت الجولة وجاوبت {score} من 12 من أول محاولة.", state

    state = {**state, "number": number + 1, "score": score, "first_try": True}
    return f"صح! كم حاصل {table} × {number + 1}؟", state