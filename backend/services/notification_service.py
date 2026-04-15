"""
Email notification service via SMTP.
Sends alerts at key workflow milestones and logs every notification to Supabase.
"""

from __future__ import annotations

import logging
import smtplib
from email.mime.text import MIMEText

from config import settings
from services.supabase_service import log_notification

logger = logging.getLogger(__name__)


def _send_email(subject: str, body: str) -> bool:
    """Attempt to send an email. Returns True on success, False on failure."""
    if not all([settings.SMTP_HOST, settings.SMTP_USER, settings.SMTP_PASSWORD]):
        logger.warning("SMTP not configured — skipping email send.")
        return False

    msg = MIMEText(body, "plain")
    msg["Subject"] = subject
    msg["From"] = settings.SMTP_USER
    msg["To"] = settings.NOTIFICATION_EMAIL

    try:
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
            server.starttls()
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.send_message(msg)
        return True
    except Exception:
        logger.exception("Failed to send email notification")
        return False


def notify(book_id: str, event_type: str, message: str) -> None:
    """Send an email and persist the notification in the database."""
    subject_map = {
        "outline_ready": "Book Outline Ready for Review",
        "chapter_needs_review": "Chapter Ready for Review",
        "final_draft_compiled": "Final Book Draft Compiled",
        "error": "Book Generation — Action Required",
        "paused": "Book Generation Paused — Missing Input",
    }
    subject = subject_map.get(event_type, f"Book Generation — {event_type}")
    _send_email(subject, message)

    try:
        log_notification(book_id, event_type, message)
    except Exception:
        logger.exception("Failed to persist notification to database")
