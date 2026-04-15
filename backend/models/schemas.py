from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


# ---------- Enums ----------

class OutlineNotesStatus(str, Enum):
    YES = "yes"
    NO = "no"
    NO_NOTES_NEEDED = "no_notes_needed"


class ChapterNotesStatus(str, Enum):
    YES = "yes"
    NO = "no"
    NO_NOTES_NEEDED = "no_notes_needed"


class BookOutputStatus(str, Enum):
    DRAFT = "draft"
    OUTLINE_PENDING = "outline_pending"
    OUTLINE_REVIEW = "outline_review"
    CHAPTERS_IN_PROGRESS = "chapters_in_progress"
    FINAL_REVIEW = "final_review"
    PAUSED = "paused"
    COMPILED = "compiled"


class ChapterStatus(str, Enum):
    PENDING = "pending"
    GENERATING = "generating"
    REVIEW = "review"
    APPROVED = "approved"
    REGENERATING = "regenerating"


# ---------- Book Schemas ----------

class BookCreate(BaseModel):
    title: str
    notes_on_outline_before: Optional[str] = None


class BookUpdate(BaseModel):
    notes_on_outline_before: Optional[str] = None
    notes_on_outline_after: Optional[str] = None
    status_outline_notes: Optional[OutlineNotesStatus] = None
    final_review_notes: Optional[str] = None
    final_review_notes_status: Optional[OutlineNotesStatus] = None


class BookResponse(BaseModel):
    id: str
    title: str
    notes_on_outline_before: Optional[str] = None
    outline: Optional[str] = None
    notes_on_outline_after: Optional[str] = None
    status_outline_notes: Optional[str] = None
    final_review_notes: Optional[str] = None
    final_review_notes_status: Optional[str] = None
    book_output_status: Optional[str] = None
    output_file_path: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


# ---------- Chapter Schemas ----------

class ChapterUpdate(BaseModel):
    chapter_notes: Optional[str] = None
    chapter_notes_status: Optional[ChapterNotesStatus] = None


class ChapterResponse(BaseModel):
    id: str
    book_id: str
    chapter_number: int
    title: Optional[str] = None
    content: Optional[str] = None
    summary: Optional[str] = None
    chapter_notes: Optional[str] = None
    chapter_notes_status: Optional[str] = None
    status: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


# ---------- Import Schemas ----------

class ExcelRow(BaseModel):
    title: str
    notes_on_outline_before: Optional[str] = None
    status_outline_notes: Optional[str] = None


class ImportResponse(BaseModel):
    imported_count: int
    book_ids: list[str]


# ---------- Generic ----------

class MessageResponse(BaseModel):
    message: str
    book_id: Optional[str] = None
    status: Optional[str] = None
