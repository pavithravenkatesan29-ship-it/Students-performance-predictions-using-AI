from functools import lru_cache
from pathlib import Path

import chromadb

from app.config import get_settings


GUIDANCE_FILE = Path(__file__).resolve().parents[1] / "data" / "academic_guidance.txt"


def _chunks(text: str, max_chars: int = 700) -> list[str]:
    paragraphs = [part.strip() for part in text.split("\n\n") if part.strip()]
    chunks = []
    current = ""
    for paragraph in paragraphs:
        if current and len(current) + len(paragraph) + 2 > max_chars:
            chunks.append(current)
            current = ""
        current = f"{current}\n\n{paragraph}".strip()
    if current:
        chunks.append(current)
    return chunks


@lru_cache
def get_collection():
    settings = get_settings()
    client = chromadb.PersistentClient(path=settings.chroma_persist_directory)
    collection = client.get_or_create_collection(
        name="academic_guidance",
        metadata={"description": "General study and academic support guidance"},
    )
    if collection.count() == 0:
        documents = _chunks(GUIDANCE_FILE.read_text(encoding="utf-8"))
        collection.add(
            ids=[f"guidance-{index}" for index in range(len(documents))],
            documents=documents,
            metadatas=[{"source": "Academic study guidance"} for _ in documents],
        )
    return collection


def retrieve_guidance(question: str, count: int = 3) -> tuple[str, list[str]]:
    collection = get_collection()
    result = collection.query(query_texts=[question], n_results=min(count, collection.count()))
    documents = result.get("documents", [[]])[0]
    metadatas = result.get("metadatas", [[]])[0]
    sources = sorted(
        {item.get("source", "Academic study guidance") for item in metadatas if item}
    )
    return "\n\n".join(documents), sources
