"""Backend-only Google Sheets synchronization service with safe retries & deduplication."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import gspread
from flask import current_app
from google.oauth2.service_account import Credentials

from extensions import db
from models import ContactMessage

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

SHEET_HEADERS = [
    "ID",
    "Created At (UTC)",
    "Name",
    "Email",
    "Subject",
    "Message",
    "Consent",
    "Submission Hash",
]


def _load_credentials(app_config: dict[str, Any]) -> Credentials | None:
    """Load Google service account credentials strictly from backend configuration."""
    raw_json = app_config.get("GOOGLE_SERVICE_ACCOUNT_JSON")
    creds_file = app_config.get("GOOGLE_CREDENTIALS_FILE")

    if raw_json:
        info = json.loads(raw_json)
        return Credentials.from_service_account_info(info, scopes=SCOPES)

    if creds_file and Path(creds_file).is_file():
        return Credentials.from_service_account_file(creds_file, scopes=SCOPES)

    return None


def _get_worksheet(app_config: dict[str, Any]):
    """Authorize gspread client and return target worksheet, ensuring header row."""
    sheet_id = app_config.get("GOOGLE_SHEET_ID")
    if not sheet_id:
        raise RuntimeError("GOOGLE_SHEET_ID is not configured.")

    creds = _load_credentials(app_config)
    if creds is None:
        raise RuntimeError("Google service account credentials are not configured.")

    client = gspread.authorize(creds)
    spreadsheet = client.open_by_key(sheet_id)
    worksheet_name = app_config.get("GOOGLE_WORKSHEET_NAME") or "ContactMessages"

    try:
        worksheet = spreadsheet.worksheet(worksheet_name)
    except gspread.WorksheetNotFound:
        worksheet = spreadsheet.add_worksheet(title=worksheet_name, rows=1000, cols=len(SHEET_HEADERS))

    existing_headers = worksheet.row_values(1)
    if existing_headers != SHEET_HEADERS:
        if not existing_headers:
            worksheet.append_row(SHEET_HEADERS, value_input_option="RAW")
    return worksheet


def _format_row(entry: ContactMessage) -> list[str]:
    """Serialize a ContactMessage into a clean Google Sheet row."""
    created_str = entry.created_at.isoformat() if entry.created_at else datetime.now(timezone.utc).isoformat()
    return [
        str(entry.id),
        created_str,
        entry.name,
        entry.email,
        entry.subject,
        entry.message,
        "Yes" if entry.consent_given else "No",
        entry.submission_hash,
    ]


def sync_message_to_sheets(entry: ContactMessage) -> tuple[bool, str]:
    """Synchronize a single ContactMessage to Google Sheets safely.

    Always preserves the database record even if Google Sheets is disabled or unavailable.
    Prevents duplicate rows in the sheet by checking existing ID / submission_hash values.
    """
    cfg = current_app.config
    if not cfg.get("GOOGLE_SHEETS_ENABLED"):
        entry.sheets_sync_status = "pending"
        entry.sheets_sync_error = "Google Sheets sync is not enabled in environment configuration."
        db.session.commit()
        return False, "disabled"

    entry.sheets_sync_attempts = (entry.sheets_sync_attempts or 0) + 1

    try:
        worksheet = _get_worksheet(cfg)

        # Deduplicate by database ID (col 1) or submission_hash (col 8) before appending
        existing_ids = set(worksheet.col_values(1)[1:])
        existing_hashes = set(worksheet.col_values(8)[1:])

        if str(entry.id) not in existing_ids and entry.submission_hash not in existing_hashes:
            worksheet.append_row(_format_row(entry), value_input_option="USER_ENTERED")

        entry.sheets_sync_status = "synced"
        entry.sheets_sync_error = None
        entry.sheets_synced_at = datetime.now(timezone.utc)
        db.session.commit()
        return True, "synced"
    except Exception as exc:
        current_app.logger.warning(
            "Google Sheets sync deferred/failed for message id=%s: %s",
            entry.id,
            type(exc).__name__,
        )
        entry.sheets_sync_status = "failed"
        entry.sheets_sync_error = f"{type(exc).__name__}: {str(exc)[:240]}"
        db.session.commit()
        return False, entry.sheets_sync_error


def retry_pending_sheets_sync(limit: int = 25) -> dict[str, int]:
    """Retry synchronizing pending or failed ContactMessages safely."""
    candidates = (
        ContactMessage.query.filter(
            ContactMessage.sheets_sync_status.in_(["pending", "failed"])
        )
        .order_by(ContactMessage.created_at.asc())
        .limit(limit)
        .all()
    )

    stats = {"attempted": len(candidates), "synced": 0, "failed": 0}
    for entry in candidates:
        ok, _ = sync_message_to_sheets(entry)
        if ok:
            stats["synced"] += 1
        else:
            stats["failed"] += 1
    return stats

