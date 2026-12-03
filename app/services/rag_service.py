import re
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parents[2]
KNOWLEDGE_FILE = PROJECT_DIR / "data" / "documents" / "DIGIXAI_Knowledge_AR.md"


def load_chunks():
    text = KNOWLEDGE_FILE.read_text(encoding="utf-8-sig")
    sections = re.split(r"^## (?=DX-)", text, flags=re.MULTILINE)
    chunks = []

    # أول جزء هو عنوان الملف. المقاطع الفعلية بتبدأ بعده.
    for section in sections[1:]:
        header, body = section.strip().split("\n", 1)
        chunk_id, title = header.split(" | ", 1)
        content, separator, source = body.rpartition("\nالمصدر:")

        if not separator or not source.strip() or not content.strip():
            raise ValueError(f"تأكد من النص والمرجع في المقطع {chunk_id}")

        chunks.append({
            "id": chunk_id,
            "title": title.strip(),
            "content": content.strip(),
            "source": source.strip(),
        })

    if not chunks:
        raise ValueError("ما لقينا مقاطع بتبدأ بعنوان ## DX- داخل ملف المعرفة.")

    return chunks


if __name__ == "__main__":
    chunks = load_chunks()
    print(f"عدد المقاطع: {len(chunks)}")

    first = chunks[0]
    print(f"\n{first['id']} | {first['title']}")
    print(first["content"])
    print(f"المصدر: {first['source']}")