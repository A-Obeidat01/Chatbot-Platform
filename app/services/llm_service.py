import requests

SYSTEM_PROMPT = (
    "Answer directly in the user's language. "
    "Keep replies concise unless the user asks for details. "
    "Use relevant information from the conversation history."
)


def generate_reply(history):
    response = requests.post(
        "http://127.0.0.1:11434/api/chat",
        json={
            "model": "qwen3:4b",
            "messages": [{"role": "system", "content": SYSTEM_PROMPT}, *history],
            "options": {"num_predict": 256, "temperature": 0.3},
            "think": False,
            "stream": False,
        },
        timeout=(5, 180),
    )
    response.raise_for_status()
    return response.json()["message"]["content"].strip()