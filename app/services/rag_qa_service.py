import json

import requests

from app.services.rag_retrieval_service import search_chunks


CONTACT_NUMBER = "07777777777"

SYSTEM_PROMPT = """
You answer questions about DIGIXAI using only the supplied excerpts.
Reply in the language of the user's question. Product names such as
Power BI do not determine the language. Keep the answer short and direct.

Return JSON with these fields:
- language: the main language of the question, e.g. "ar" or "en".
- answer: only the facts that directly answer the question.
  Use an empty string if no requested fact is available.
- sources: IDs of excerpts that support the answer.
- missing: true if any requested fact is unavailable.
- contact_message: when missing is true, write a short message in the
  user's language saying which information is unavailable and asking
  them to call. End just before the phone number. Do not write a number.

If a question has two parts, answer each supported part and identify
the missing part. Never infer a price from a duration.
Do not include analysis or repeat the question.
""".strip()


def answer_question(question):
    chunks = search_chunks(question)
    sources_by_id = {chunk["id"]: chunk["source"] for chunk in chunks}

    context = "\n\n".join(
        f"[{chunk['id']}] {chunk['title']}\n{chunk['content']}"
        for chunk in chunks
    )

    schema = {
        "type": "object",
        "properties": {
            "language": {"type": "string"},
            "answer": {"type": "string"},
            "sources": {
                "type": "array",
                "items": {"type": "string", "enum": list(sources_by_id)},
            },
            "missing": {"type": "boolean"},
            "contact_message": {"type": "string"},
        },
        "required": ["language", "answer", "sources", "missing", "contact_message"],
    }

    response = requests.post(
        "http://127.0.0.1:11434/api/chat",
        json={
            "model": "qwen3:4b",
            "stream": False,
            "think": False,
            "options": {"temperature": 0, "num_predict": 256},
            "format": schema,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"Excerpts:\n{context}\n\nQuestion:\n{question}"},
            ],
        },
        timeout=(5, 180),
    )
    response.raise_for_status()
    result = json.loads(response.json()["message"]["content"])

    answer = result["answer"].strip()
    source_ids = list(dict.fromkeys(result["sources"]))
    has_answer = bool(answer and source_ids)
    parts = []

    if has_answer:
        parts.append(answer)

    if result["missing"] or not has_answer:
        language = result["language"].lower().split("-")[0]

        if not has_answer and language == "ar":
            notice = "المعلومة غير متوفرة. يرجى التواصل على الرقم"
        elif not has_answer and language == "en":
            notice = "This information is unavailable. Please call"
        else:
            notice = result["contact_message"].strip()

        parts.append(f"{notice} {CONTACT_NUMBER}.")

    if has_answer:
        references = [f"[{key}] {sources_by_id[key]}" for key in source_ids]
        parts.append("\n".join(references))

    return "\n\n".join(parts)


if __name__ == "__main__":
    while True:
        question = input("\nشو سؤالك عن DIGIXAI؟ (Enter للخروج) ").strip()
        if not question:
            break

        try:
            print(answer_question(question))
        except requests.RequestException as error:
            print(f"تعذّر الاتصال بخدمة Ollama أو إكمال الطلب: {error}")
        except (ValueError, KeyError):
            print("تعذّرت قراءة جواب الموديل. جرّب السؤال مرة ثانية.")