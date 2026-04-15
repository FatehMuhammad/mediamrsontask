from __future__ import annotations

from typing import Any, Optional

from supabase import create_client, Client

from config import settings

_client: Client | None = None


def get_client() -> Client:
    global _client
    if _client is None:
        _client = create_client(settings.SUPABASE_URL, settings.SUPABASE_KEY)
    return _client


# ------------------------------------------------------------------ Books ---

def create_book(data: dict[str, Any]) -> dict:
    resp = get_client().table("books").insert(data).execute()
    return resp.data[0]


def get_book(book_id: str) -> dict | None:
    resp = get_client().table("books").select("*").eq("id", book_id).execute()
    return resp.data[0] if resp.data else None


def list_books() -> list[dict]:
    resp = get_client().table("books").select("*").order("created_at", desc=True).execute()
    return resp.data


def update_book(book_id: str, data: dict[str, Any]) -> dict:
    resp = get_client().table("books").update(data).eq("id", book_id).execute()
    return resp.data[0]


# --------------------------------------------------------------- Chapters ---

def create_chapter(data: dict[str, Any]) -> dict:
    resp = get_client().table("chapters").insert(data).execute()
    return resp.data[0]


def get_chapter(chapter_id: str) -> dict | None:
    resp = get_client().table("chapters").select("*").eq("id", chapter_id).execute()
    return resp.data[0] if resp.data else None


def list_chapters(book_id: str) -> list[dict]:
    resp = (
        get_client()
        .table("chapters")
        .select("*")
        .eq("book_id", book_id)
        .order("chapter_number")
        .execute()
    )
    return resp.data


def update_chapter(chapter_id: str, data: dict[str, Any]) -> dict:
    resp = get_client().table("chapters").update(data).eq("id", chapter_id).execute()
    return resp.data[0]


def get_previous_chapter_summaries(book_id: str, before_chapter_number: int) -> list[dict]:
    """Return summaries of all chapters preceding *before_chapter_number*."""
    resp = (
        get_client()
        .table("chapters")
        .select("chapter_number, title, summary")
        .eq("book_id", book_id)
        .lt("chapter_number", before_chapter_number)
        .order("chapter_number")
        .execute()
    )
    return resp.data


def get_next_pending_chapter(book_id: str) -> dict | None:
    """Return the first chapter that still needs generation."""
    resp = (
        get_client()
        .table("chapters")
        .select("*")
        .eq("book_id", book_id)
        .eq("status", "pending")
        .order("chapter_number")
        .limit(1)
        .execute()
    )
    return resp.data[0] if resp.data else None


def all_chapters_approved(book_id: str) -> bool:
    chapters = list_chapters(book_id)
    if not chapters:
        return False
    return all(ch["status"] == "approved" for ch in chapters)


# ---------------------------------------------------------- Notifications ---

def log_notification(book_id: str, event_type: str, message: str) -> dict:
    resp = (
        get_client()
        .table("notifications_log")
        .insert({"book_id": book_id, "event_type": event_type, "message": message})
        .execute()
    )
    return resp.data[0]
