"""
Book lifecycle endpoints: list, get, create, update, generate outline, compile.
"""

from __future__ import annotations

import re
from fastapi import APIRouter, HTTPException

from models.schemas import (
    BookCreate,
    BookResponse,
    BookUpdate,
    MessageResponse,
)
from services import supabase_service as db
from services import llm_service as llm
from services import notification_service as notify
from services.compiler_service import compile_book

router = APIRouter()


@router.get("/", response_model=list[BookResponse])
async def list_books():
    return db.list_books()


@router.get("/{book_id}", response_model=BookResponse)
async def get_book(book_id: str):
    book = db.get_book(book_id)
    if not book:
        raise HTTPException(404, "Book not found")
    return book


@router.post("/", response_model=BookResponse, status_code=201)
async def create_book(payload: BookCreate):
    data = payload.model_dump(exclude_none=True)
    data["book_output_status"] = "draft"
    return db.create_book(data)


@router.patch("/{book_id}", response_model=BookResponse)
async def update_book(book_id: str, payload: BookUpdate):
    if not db.get_book(book_id):
        raise HTTPException(404, "Book not found")
    data = payload.model_dump(exclude_none=True)
    return db.update_book(book_id, data)


# -------------------------------------------------- Outline generation ---

@router.post("/{book_id}/generate-outline", response_model=MessageResponse)
async def generate_outline(book_id: str):
    """
    Gating logic:
    - notes_on_outline_before must exist.
    - If status_outline_notes == 'yes', wait for notes.
    - If 'no' or empty, pause.
    - If 'no_notes_needed', proceed.
    """
    book = db.get_book(book_id)
    if not book:
        raise HTTPException(404, "Book not found")

    if not book.get("notes_on_outline_before"):
        notify.notify(book_id, "paused", f'Book "{book["title"]}" paused — notes_on_outline_before is required.')
        raise HTTPException(400, "Cannot generate outline: notes_on_outline_before is required.")

    status = (book.get("status_outline_notes") or "").lower()
    if status == "yes":
        return MessageResponse(
            message="Waiting for editor to provide outline notes.",
            book_id=book_id,
            status="waiting",
        )
    if status not in ("no_notes_needed",):
        db.update_book(book_id, {"book_output_status": "paused"})
        notify.notify(book_id, "paused", f'Book "{book["title"]}" paused — status_outline_notes is "{status}".')
        return MessageResponse(
            message=f"Paused. status_outline_notes is '{status}'. Set to 'no_notes_needed' to proceed.",
            book_id=book_id,
            status="paused",
        )

    db.update_book(book_id, {"book_output_status": "outline_pending"})

    outline = llm.generate_outline(
        title=book["title"],
        notes_before=book["notes_on_outline_before"],
        notes_after=book.get("notes_on_outline_after"),
    )

    _create_chapter_stubs(book_id, outline)

    db.update_book(book_id, {
        "outline": outline,
        "book_output_status": "outline_review",
    })

    notify.notify(
        book_id,
        "outline_ready",
        f'Outline for "{book["title"]}" is ready for review.',
    )

    return MessageResponse(
        message="Outline generated successfully.",
        book_id=book_id,
        status="outline_review",
    )


def _create_chapter_stubs(book_id: str, outline: str) -> None:
    """Parse the outline and insert pending chapter rows."""
    existing = db.list_chapters(book_id)
    if existing:
        return

    chapter_pattern = re.compile(
        r"(?:^|\n)\s*(?:Chapter\s+)?(\d+)[.:]\s*(.+)",
        re.IGNORECASE,
    )
    matches = chapter_pattern.findall(outline)
    if not matches:
        matches = [(str(i + 1), line.strip()) for i, line in enumerate(outline.strip().split("\n")) if line.strip()]

    for num_str, title in matches:
        db.create_chapter({
            "book_id": book_id,
            "chapter_number": int(num_str),
            "title": title.strip(),
            "status": "pending",
        })


# ----------------------------------------------- Regenerate outline ---

@router.post("/{book_id}/regenerate-outline", response_model=MessageResponse)
async def regenerate_outline(book_id: str):
    """Re-generate outline incorporating notes_on_outline_after."""
    book = db.get_book(book_id)
    if not book:
        raise HTTPException(404, "Book not found")

    if not book.get("notes_on_outline_after"):
        raise HTTPException(400, "No notes_on_outline_after provided for regeneration.")

    outline = llm.generate_outline(
        title=book["title"],
        notes_before=book["notes_on_outline_before"] or "",
        notes_after=book["notes_on_outline_after"],
    )

    db.update_book(book_id, {
        "outline": outline,
        "book_output_status": "outline_review",
    })

    notify.notify(book_id, "outline_ready", f'Revised outline for "{book["title"]}" is ready.')

    return MessageResponse(message="Outline regenerated.", book_id=book_id, status="outline_review")


# ------------------------------------------------- Approve outline ---

@router.post("/{book_id}/approve-outline", response_model=MessageResponse)
async def approve_outline(book_id: str):
    """Mark outline as approved and move to chapter generation stage."""
    book = db.get_book(book_id)
    if not book:
        raise HTTPException(404, "Book not found")
    if not book.get("outline"):
        raise HTTPException(400, "No outline to approve.")

    db.update_book(book_id, {
        "status_outline_notes": "no_notes_needed",
        "book_output_status": "chapters_in_progress",
    })
    return MessageResponse(message="Outline approved. Ready for chapter generation.", book_id=book_id, status="chapters_in_progress")


# -------------------------------------------------- Final compilation ---

@router.post("/{book_id}/compile", response_model=MessageResponse)
async def compile_final(book_id: str):
    """
    Compile all chapters into a .txt file.
    Gating: final_review_notes_status must be 'no_notes_needed' OR notes must exist.
    """
    book = db.get_book(book_id)
    if not book:
        raise HTTPException(404, "Book not found")

    review_status = (book.get("final_review_notes_status") or "").lower()
    if review_status == "yes":
        return MessageResponse(message="Waiting for final review notes.", book_id=book_id, status="waiting")
    if review_status != "no_notes_needed" and not book.get("final_review_notes"):
        db.update_book(book_id, {"book_output_status": "paused"})
        notify.notify(book_id, "paused", f'Book "{book["title"]}" paused — final review status is "{review_status}".')
        return MessageResponse(
            message="Paused. Set final_review_notes_status to 'no_notes_needed' or provide notes.",
            book_id=book_id,
            status="paused",
        )

    if not db.all_chapters_approved(book_id):
        raise HTTPException(400, "Not all chapters are approved yet.")

    filepath = compile_book(book_id)

    notify.notify(
        book_id,
        "final_draft_compiled",
        f'Final draft for "{book["title"]}" compiled at {filepath}.',
    )

    return MessageResponse(
        message=f"Book compiled successfully: {filepath}",
        book_id=book_id,
        status="compiled",
    )
