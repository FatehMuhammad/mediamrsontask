"""
Excel import endpoint — upload a .xlsx file and create book records from it.
"""

from __future__ import annotations

import shutil
import tempfile
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile

from models.schemas import ImportResponse
from services.excel_service import parse_excel
from services import supabase_service as db

router = APIRouter()


@router.post("/excel", response_model=ImportResponse)
async def import_from_excel(file: UploadFile = File(...)):
    if not file.filename or not file.filename.endswith(".xlsx"):
        raise HTTPException(400, "Please upload a .xlsx file.")

    with tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx") as tmp:
        shutil.copyfileobj(file.file, tmp)
        tmp_path = tmp.name

    try:
        rows = parse_excel(tmp_path)
    except ValueError as exc:
        raise HTTPException(400, str(exc))
    finally:
        Path(tmp_path).unlink(missing_ok=True)

    if not rows:
        raise HTTPException(400, "No valid rows found in the Excel file.")

    book_ids: list[str] = []
    for row in rows:
        book_data = {
            "title": row["title"],
            "book_output_status": "draft",
        }
        if row.get("notes_on_outline_before"):
            book_data["notes_on_outline_before"] = row["notes_on_outline_before"]
        if row.get("status_outline_notes") in ("yes", "no", "no_notes_needed"):
            book_data["status_outline_notes"] = row["status_outline_notes"]

        book = db.create_book(book_data)
        book_ids.append(book["id"])

    return ImportResponse(imported_count=len(book_ids), book_ids=book_ids)
