import os
from collections.abc import Iterator
from typing import Any, Literal, TypedDict

from dotenv import load_dotenv
from google import genai
from google.genai import types
from pinecone import Hit, Pinecone


INSUFFICIENT_EVIDENCE = "Insufficient evidence in indexed sources to answer this question."


class RetrievedSource(TypedDict):
    id: int
    source: str
    page: int | float | str | None
    snippet: str


class TokenEvent(TypedDict):
    type: Literal["token"]
    text: str


class DoneEvent(TypedDict):
    type: Literal["done"]
    sources: list[RetrievedSource]


def search_similar_chunks(query_text: str, top_k: int = 3) -> list[Hit]:
    """Return the top matching chunks from the fintech support index."""
    if not query_text.strip():
        raise ValueError("query_text must not be empty.")
    if top_k < 1:
        raise ValueError("top_k must be at least 1.")

    load_dotenv()
    api_key = os.getenv("PINECONE_API_KEY")
    if not api_key:
        raise ValueError("PINECONE_API_KEY must be set to search the vector store.")

    pinecone = Pinecone(api_key=api_key)
    index = pinecone.Index("fintech-support-index")
    response = index.search(
        namespace="fintech-support",
        top_k=top_k,
        inputs={"text": query_text},
        fields=["chunk_text", "source", "page"],
    )
    return response.result.hits


def _hit_fields(hit: Hit) -> dict[str, Any]:
    fields = hit.get("fields", {}) if isinstance(hit, dict) else getattr(hit, "fields", {})
    return fields or {}


def _normalize_page(page: Any) -> int | float | str | None:
    if isinstance(page, float) and page.is_integer():
        return int(page)
    if isinstance(page, str):
        try:
            numeric_page = float(page)
        except ValueError:
            return page
        if numeric_page.is_integer():
            return int(numeric_page)
    if isinstance(page, (int, float)) or page is None:
        return page
    return str(page)


def _format_hits_and_sources(
    hits: list[Hit],
) -> tuple[str, list[RetrievedSource]]:
    blocks: list[str] = []
    sources: list[RetrievedSource] = []
    for idx, hit in enumerate(hits, start=1):
        fields = _hit_fields(hit)
        chunk_text = fields.get("chunk_text", "")
        if not isinstance(chunk_text, str):
            continue
        chunk_text = chunk_text.strip()
        if chunk_text:
            source = fields.get("source") or "Unknown source"
            source = source if isinstance(source, str) else str(source)
            page = _normalize_page(fields.get("page"))
            source_label = f"{source}"
            if page is not None:
                source_label += f" | page {page}"
            blocks.append(f"[Source {idx} | {source_label}]\n{chunk_text}")
            sources.append({
                "id": idx,
                "source": source,
                "page": page,
                "snippet": chunk_text,
            })
    return "\n\n".join(blocks), sources


def _format_hits_for_prompt(hits: list[Hit]) -> str:
    """Convert Pinecone Hit objects into labeled context blocks."""
    context, _ = _format_hits_and_sources(hits)
    return context


def _system_instruction() -> str:
    return (
        "You are a fintech support and compliance Q&A assistant. Answer ONLY using the provided SOURCES. "
        "Use clear, concise support guidance and cite every factual claim inline using [Source X], "
        "where X matches the numbered source block. "
        "Do not provide regulatory advice beyond the sources, assume missing facts, or invent citations. "
        "Clearly distinguish policy requirements from general support guidance, and flag any unclear or missing compliance details. "
        "If the SOURCES do not contain enough information to answer, reply exactly: "
        f"'{INSUFFICIENT_EVIDENCE}'"
    )


def _build_prompt(question: str, context: str) -> str:
    return f"""SOURCES:
{context}

QUESTION:
{question}
"""


def answer_fintech_support_question_with_sources(
    question: str,
    top_k: int = 3,
) -> tuple[str, list[RetrievedSource]]:
    """Retrieve fintech support chunks from Pinecone and generate a grounded answer via Gemini."""
    load_dotenv()
    gemini_key = os.getenv("GEMINI_API_KEY")
    if not gemini_key:
        raise ValueError("GEMINI_API_KEY must be set to generate answers.")

    hits = search_similar_chunks(question, top_k=top_k)
    context, sources = _format_hits_and_sources(hits)

    if not context:
        return INSUFFICIENT_EVIDENCE, []

    client = genai.Client(api_key=gemini_key)
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=_build_prompt(question, context),
        config=types.GenerateContentConfig(
            system_instruction=_system_instruction(),
            temperature=0.0,
        ),
    )
    answer = (response.text or "").strip()
    if answer == INSUFFICIENT_EVIDENCE:
        return answer, []
    return answer, sources


def stream_fintech_support_question_with_sources(
    question: str,
    top_k: int = 3,
) -> Iterator[TokenEvent | DoneEvent]:
    """Yield generated answer text as it arrives, then the matching sources."""
    load_dotenv()
    gemini_key = os.getenv("GEMINI_API_KEY")
    if not gemini_key:
        raise ValueError("GEMINI_API_KEY must be set to generate answers.")

    hits = search_similar_chunks(question, top_k=top_k)
    context, sources = _format_hits_and_sources(hits)
    if not context:
        yield {"type": "token", "text": INSUFFICIENT_EVIDENCE}
        yield {"type": "done", "sources": []}
        return

    client = genai.Client(api_key=gemini_key)
    response_stream = client.models.generate_content_stream(
        model="gemini-3.5-flash-lite",
        contents=_build_prompt(question, context),
        config=types.GenerateContentConfig(
            system_instruction=_system_instruction(),
            temperature=0.0,
        ),
    )
    answer_parts: list[str] = []
    for chunk in response_stream:
        text = chunk.text or ""
        if text:
            answer_parts.append(text)
            yield {"type": "token", "text": text}

    answer = "".join(answer_parts).strip()
    yield {
        "type": "done",
        "sources": [] if answer == INSUFFICIENT_EVIDENCE else sources,
    }


def answer_fintech_support_question(question: str, top_k: int = 3) -> str:
    """Return a grounded answer without its retrieved source metadata."""
    answer, _ = answer_fintech_support_question_with_sources(question, top_k=top_k)
    return answer