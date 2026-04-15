"""
OpenAI integration for outline generation, chapter writing, and summarisation.
"""

from __future__ import annotations

from openai import OpenAI

from config import settings
from prompts.templates import (
    outline_system,
    outline_user,
    chapter_system,
    chapter_user,
    summary_system,
    summary_user,
)

_openai: OpenAI | None = None

GENERATION_MODEL = "gpt-4o"
SUMMARY_MODEL = "gpt-4o-mini"


def _get_client() -> OpenAI:
    global _openai
    if _openai is None:
        _openai = OpenAI(api_key=settings.OPENAI_API_KEY)
    return _openai


def _chat(system: str, user: str, model: str = GENERATION_MODEL) -> str:
    response = _get_client().chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        temperature=0.7,
    )
    return response.choices[0].message.content or ""


# ----------------------------------------------------------------- Outline ---

def generate_outline(
    title: str,
    notes_before: str,
    notes_after: str | None = None,
) -> str:
    """Generate (or regenerate) a book outline via the LLM."""
    return _chat(
        outline_system(),
        outline_user(title, notes_before, revision_notes=notes_after),
    )


# ---------------------------------------------------------------- Chapter ---

def generate_chapter(
    book_title: str,
    chapter_number: int,
    chapter_title: str,
    outline_section: str,
    previous_summaries: list[dict],
    editor_notes: str | None = None,
) -> str:
    """Generate a full chapter, injecting previous-chapter summaries as context."""
    summaries_text = "\n".join(
        f"Chapter {s['chapter_number']}: {s.get('title', '')} — {s.get('summary', '')}"
        for s in previous_summaries
    )
    return _chat(
        chapter_system(book_title, summaries_text),
        chapter_user(chapter_number, chapter_title, outline_section, editor_notes),
    )


# ---------------------------------------------------------------- Summary ---

def generate_summary(chapter_number: int, chapter_title: str, content: str) -> str:
    """Produce a concise summary of a chapter (used for context chaining)."""
    return _chat(
        summary_system(),
        summary_user(chapter_number, chapter_title, content),
        model=SUMMARY_MODEL,
    )
