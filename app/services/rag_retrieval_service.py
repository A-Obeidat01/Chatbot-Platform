from functools import cache

import requests

from app.services.rag_service import load_chunks


def embed(texts):
    response = requests.post(
        "http://127.0.0.1:11434/api/embed",
        json={"model": "bge-m3", "input": texts},
        timeout=(5, 180),
    )
    response.raise_for_status()
    return response.json()["embeddings"]


@cache
def build_index():
    chunks = load_chunks()
    texts = [f"{chunk['title']}\n{chunk['content']}" for chunk in chunks]
    vectors = embed(texts)
    return list(zip(chunks, vectors, strict=True))


def search_chunks(question, top_k=3):
    index = build_index()
    question_vector = embed([question])[0]
    results = []

    for chunk, vector in index:
        score = sum(a * b for a, b in zip(question_vector, vector, strict=True))
        results.append({**chunk, "score": score})

    results.sort(key=lambda item: item["score"], reverse=True)
    return results[:top_k]


if __name__ == "__main__":
    question = input("شو سؤالك عن DIGIXAI؟ ").strip()

    if question:
        for result in search_chunks(question):
            print(f"\n{result['id']} | {result['title']}")
            print(result["content"])
            print(f"المصدر: {result['source']}")