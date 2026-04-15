"""
Centralised LLM prompt templates for the book generation pipeline.
Each function returns a (system_message, user_message) tuple.
"""

from __future__ import annotations


# ----------------------------------------------------------------- Outline ---

def outline_system() -> str:
    return (
        "You are an expert book architect. Your job is to create detailed, "
        "well-structured book outlines. Each outline must include numbered "
        "chapters with clear titles and 3-5 bullet-point sub-topics per chapter. "
        "The outline should flow logically and cover the subject comprehensively."
    )


def outline_user(title: str, notes: str, revision_notes: str | None = None) -> str:
    prompt = (
        f'Create a detailed book outline for a book titled "{title}".\n\n'
        f"Editor's guidance:\n{notes}\n"
    )
    if revision_notes:
        prompt += (
            f"\nThe editor reviewed a previous outline and provided these "
            f"revision notes — incorporate them:\n{revision_notes}\n"
        )
    prompt += (
        "\nFormat the outline as:\n"
        "Chapter 1: <Title>\n"
        "  - Sub-topic A\n"
        "  - Sub-topic B\n"
        "  ...\n\n"
        "Include as many chapters as needed to cover the topic thoroughly."
    )
    return prompt


# ---------------------------------------------------------------- Chapter ---

def chapter_system(book_title: str, chapter_summaries_text: str) -> str:
    base = (
        f'You are writing a book titled "{book_title}". '
        "Write in a clear, engaging, and informative style. "
        "Maintain consistent tone and terminology with previous chapters."
    )
    if chapter_summaries_text:
        base += (
            "\n\nHere are summaries of all previous chapters for context — "
            "ensure continuity:\n" + chapter_summaries_text
        )
    return base


def chapter_user(
    chapter_number: int,
    chapter_title: str,
    outline_section: str,
    editor_notes: str | None = None,
) -> str:
    prompt = (
        f"Write Chapter {chapter_number}: {chapter_title}\n\n"
        f"Outline for this chapter:\n{outline_section}\n\n"
        "Write the full chapter content. Be thorough and detailed."
    )
    if editor_notes:
        prompt += (
            f"\n\nThe editor provided these notes for this chapter — "
            f"follow them closely:\n{editor_notes}"
        )
    return prompt


# ---------------------------------------------------------------- Summary ---

def summary_system() -> str:
    return (
        "You are a precise summariser. Given a book chapter, produce a concise "
        "summary (150-250 words) capturing the key points, themes, and any "
        "narrative progression. This summary will be used as context when "
        "writing subsequent chapters."
    )


def summary_user(chapter_number: int, chapter_title: str, chapter_content: str) -> str:
    return (
        f"Summarise the following chapter.\n\n"
        f"Chapter {chapter_number}: {chapter_title}\n\n"
        f"{chapter_content}"
    )
