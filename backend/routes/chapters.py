"""
Chapter endpoints: list, get, update notes, generate, regenerate, approve.
"""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from models.schemas import ChapterResponse, ChapterUpdate, MessageResponse
from services import supabase_service as db
from services import llm_service as llm
from services import notification_service as notify

router = APIRouter()


@router.get("/book/{book_id}", response_model=list[ChapterResponse])
async def list_chapters(book_id: str):
    return db.list_chapters(book_id)


@router.get("/{chapter_id}", response_model=ChapterResponse)
async def get_chapter(chapter_id: str):
    ch = db.get_chapter(chapter_id)
    if not ch:
        raise HTTPException(404, "Chapter not found")
    return ch


@router.patch("/{chapter_id}", response_model=ChapterResponse)
async def update_chapter(chapter_id: str, payload: ChapterUpdate):
    ch = db.get_chapter(chapter_id)
    if not ch:
        raise HTTPException(404, "Chapter not found")
    data = payload.model_dump(exclude_none=True)
    return db.update_chapter(chapter_id, data)


# ---------------------------------------------- Generate single chapter ---

@router.post("/{chapter_id}/generate", response_model=MessageResponse)
async def generate_chapter(chapter_id: str):
    """
    Generate a chapter's content using LLM with context from previous chapter summaries.
    Gating:
    - chapter_notes_status == 'yes'  -> wait
    - 'no_notes_needed'              -> proceed
    - 'no' / empty                   -> pause
    """
    ch = db.get_chapter(chapter_id)
    if not ch:
        raise HTTPException(404, "Chapter not found")

    book = db.get_book(ch["book_id"])
    if not book:
        raise HTTPException(404, "Associated book not found")

    status = (ch.get("chapter_notes_status") or "").lower()
    if status == "yes":
        return MessageResponse(
            message=f"Waiting for editor notes on Chapter {ch['chapter_number']}.",
            book_id=ch["book_id"],
            status="waiting",
        )
    if status not in ("no_notes_needed",):
        db.update_chapter(chapter_id, {"status": "pending"})
        notify.notify(
            ch["book_id"],
            "paused",
            f"Chapter {ch['chapter_number']} of \"{book['title']}\" paused — chapter_notes_status is \"{status}\".",
        )
        return MessageResponse(
            message=f"Paused. Set chapter_notes_status to 'no_notes_needed' to proceed.",
            book_id=ch["book_id"],
            status="paused",
        )

    db.update_chapter(chapter_id, {"status": "generating"})

    previous_summaries = db.get_previous_chapter_summaries(
        ch["book_id"], ch["chapter_number"]
    )

    outline_section = _extract_chapter_outline(
        book.get("outline", ""), ch["chapter_number"], ch.get("title", "")
    )

    content = llm.generate_chapter(
        book_title=book["title"],
        chapter_number=ch["chapter_number"],
        chapter_title=ch.get("title") or f"Chapter {ch['chapter_number']}",
        outline_section=outline_section,
        previous_summaries=previous_summaries,
        editor_notes=ch.get("chapter_notes"),
    )

    summary = llm.generate_summary(
        ch["chapter_number"],
        ch.get("title") or f"Chapter {ch['chapter_number']}",
        content,
    )

    db.update_chapter(chapter_id, {
        "content": content,
        "summary": summary,
        "status": "review",
    })

    notify.notify(
        ch["book_id"],
        "chapter_needs_review",
        f"Chapter {ch['chapter_number']} of \"{book['title']}\" is ready for review.",
    )

    return MessageResponse(
        message=f"Chapter {ch['chapter_number']} generated and ready for review.",
        book_id=ch["book_id"],
        status="review",
    )


# ---------------------------------------------- Regenerate chapter ---

@router.post("/{chapter_id}/regenerate", response_model=MessageResponse)
async def regenerate_chapter(chapter_id: str):
    """Re-generate using existing chapter_notes as revision guidance."""
    ch = db.get_chapter(chapter_id)
    if not ch:
        raise HTTPException(404, "Chapter not found")
    if not ch.get("chapter_notes"):
        raise HTTPException(400, "No chapter_notes provided for regeneration.")

    book = db.get_book(ch["book_id"])
    if not book:
        raise HTTPException(404, "Book not found")

    db.update_chapter(chapter_id, {"status": "regenerating"})

    previous_summaries = db.get_previous_chapter_summaries(
        ch["book_id"], ch["chapter_number"]
    )
    outline_section = _extract_chapter_outline(
        book.get("outline", ""), ch["chapter_number"], ch.get("title", "")
    )

    content = llm.generate_chapter(
        book_title=book["title"],
        chapter_number=ch["chapter_number"],
        chapter_title=ch.get("title") or f"Chapter {ch['chapter_number']}",
        outline_section=outline_section,
        previous_summaries=previous_summaries,
        editor_notes=ch.get("chapter_notes"),
    )

    summary = llm.generate_summary(
        ch["chapter_number"],
        ch.get("title") or f"Chapter {ch['chapter_number']}",
        content,
    )

    db.update_chapter(chapter_id, {
        "content": content,
        "summary": summary,
        "status": "review",
        "chapter_notes": None,
    })

    return MessageResponse(
        message=f"Chapter {ch['chapter_number']} regenerated.",
        book_id=ch["book_id"],
        status="review",
    )


# ---------------------------------------------- Approve chapter ---

@router.post("/{chapter_id}/approve", response_model=MessageResponse)
async def approve_chapter(chapter_id: str):
    ch = db.get_chapter(chapter_id)
    if not ch:
        raise HTTPException(404, "Chapter not found")
    if not ch.get("content"):
        raise HTTPException(400, "Chapter has no content to approve.")

    db.update_chapter(chapter_id, {
        "status": "approved",
        "chapter_notes_status": "no_notes_needed",
    })

    book_id = ch["book_id"]
    if db.all_chapters_approved(book_id):
        db.update_book(book_id, {"book_output_status": "final_review"})

    return MessageResponse(
        message=f"Chapter {ch['chapter_number']} approved.",
        book_id=book_id,
        status="approved",
    )


# ---------------------------------------------- Generate next pending ---

@router.post("/book/{book_id}/generate-next", response_model=MessageResponse)
async def generate_next_chapter(book_id: str):
    """Convenience: find the next pending chapter and generate it."""
    ch = db.get_next_pending_chapter(book_id)
    if not ch:
        return MessageResponse(
            message="No pending chapters remaining.",
            book_id=book_id,
            status="all_generated",
        )
    return await generate_chapter(ch["id"])


# ---------------------------------------------- Helpers ---

def _extract_chapter_outline(full_outline: str, chapter_number: int, chapter_title: str) -> str:
    """Best-effort extraction of the section of the outline for a given chapter."""
    if not full_outline:
        return f"Chapter {chapter_number}: {chapter_title}"

    lines = full_outline.split("\n")
    capturing = False
    section_lines: list[str] = []

    for line in lines:
        stripped = line.strip().lower()
        if f"chapter {chapter_number}" in stripped or f"chapter{chapter_number}" in stripped:
            capturing = True
            section_lines.append(line)
            continue
        if capturing:
            if stripped.startswith("chapter ") and f"chapter {chapter_number}" not in stripped:
                break
            section_lines.append(line)

    return "\n".join(section_lines) if section_lines else f"Chapter {chapter_number}: {chapter_title}"
