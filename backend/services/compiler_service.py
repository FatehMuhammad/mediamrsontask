"""
Final book compilation — assembles all approved chapters into a .txt file.
"""

from __future__ import annotations

import os
import re
from pathlib import Path

from config import settings
from services.supabase_service import get_book, list_chapters, update_book


def _sanitise_filename(title: str) -> str:
    return re.sub(r'[\\/*?:"<>|]', "", title).strip().replace(" ", "_")[:80]


def compile_book(book_id: str) -> str:
    """
    Compile all chapters for a book into a single .txt file.
    Returns the absolute path to the generated file.
    """
    book = get_book(book_id)
    if book is None:
        raise ValueError(f"Book {book_id} not found.")

    chapters = list_chapters(book_id)
    if not chapters:
        raise ValueError("No chapters found for this book.")

    title = book["title"]
    lines: list[str] = [
        title.upper(),
        "=" * len(title),
        "",
    ]

    if book.get("outline"):
        lines += ["OUTLINE", "-" * 7, "", book["outline"], "", ""]

    for ch in chapters:
        ch_title = ch.get("title") or f"Chapter {ch['chapter_number']}"
        lines += [
            f"CHAPTER {ch['chapter_number']}: {ch_title}",
            "-" * (len(ch_title) + 12),
            "",
            ch.get("content") or "(No content)",
            "",
            "",
        ]

    output_dir = Path(settings.OUTPUT_DIR)
    output_dir.mkdir(parents=True, exist_ok=True)
    filename = f"{_sanitise_filename(title)}.txt"
    filepath = output_dir / filename

    filepath.write_text("\n".join(lines), encoding="utf-8")

    update_book(book_id, {
        "output_file_path": str(filepath),
        "book_output_status": "compiled",
    })

    return str(filepath)
