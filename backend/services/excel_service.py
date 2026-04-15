"""
Parse a local .xlsx file and return a list of book-input rows.
Expected columns: title, notes_on_outline_before, status_outline_notes
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from openpyxl import load_workbook


EXPECTED_HEADERS = {"title", "notes_on_outline_before", "status_outline_notes"}


def parse_excel(file_path: str | Path) -> list[dict[str, Any]]:
    """Read the Excel workbook and return one dict per non-empty row."""
    wb = load_workbook(file_path, read_only=True, data_only=True)
    ws = wb.active
    if ws is None:
        raise ValueError("Workbook has no active sheet.")

    rows = list(ws.iter_rows(values_only=True))
    if not rows:
        raise ValueError("Excel file is empty.")

    headers = [str(cell).strip().lower() if cell else "" for cell in rows[0]]

    missing = EXPECTED_HEADERS - set(headers)
    if "title" not in headers:
        raise ValueError(f"Missing required 'title' column. Found: {headers}")

    results: list[dict[str, Any]] = []
    for row in rows[1:]:
        record = {headers[i]: (row[i] if i < len(row) else None) for i in range(len(headers))}
        if not record.get("title"):
            continue
        record["title"] = str(record["title"]).strip()
        if record.get("notes_on_outline_before"):
            record["notes_on_outline_before"] = str(record["notes_on_outline_before"]).strip()
        if record.get("status_outline_notes"):
            record["status_outline_notes"] = str(record["status_outline_notes"]).strip().lower()
        results.append(record)

    wb.close()
    return results
