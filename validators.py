"""Input validation, sanitization, CSV safety, and rate limiting helpers."""

import re
import time
from collections import defaultdict, deque
from threading import Lock
from email_validator import EmailNotValidError, validate_email

CONTROL_CHARS_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
HTML_TAG_RE = re.compile(r"<[^>]+>")
MULTI_SPACE_RE = re.compile(r"[ \t]{2,}")


def sanitize_text(value: str | None, *, preserve_newlines: bool = False) -> str:
    """Strip control characters, HTML tags, and excess whitespace from user input."""
    if not isinstance(value, str):
        return ""
    cleaned = CONTROL_CHARS_RE.sub("", value)
    cleaned = HTML_TAG_RE.sub("", cleaned)
    if preserve_newlines:
        lines = [MULTI_SPACE_RE.sub(" ", line).strip() for line in cleaned.splitlines()]
        cleaned = "\n".join(lines).strip()
        cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    else:
        cleaned = MULTI_SPACE_RE.sub(" ", cleaned.replace("\r", " ").replace("\n", " ")).strip()
    return cleaned


def csv_safe_cell(value: str) -> str:
    """Prevent CSV formula injection when writing user strings to contacts.csv."""
    if value and value[0] in ("=", "+", "-", "@", "\t", "\r"):
        return f"'{value}"
    return value


def validate_contact_payload(payload: dict) -> tuple[dict, dict]:
    """Validate and sanitize contact form fields (name, email, company, message).

    Returns (cleaned_data, field_errors).
    """
    errors: dict[str, str] = {}

    raw_name = sanitize_text(payload.get("name"))
    raw_email = sanitize_text(payload.get("email")).lower()
    raw_company = sanitize_text(payload.get("company"))
    raw_message = sanitize_text(payload.get("message"), preserve_newlines=True)

    if not raw_name:
        errors["name"] = "Please enter your name."
    elif len(raw_name) < 2:
        errors["name"] = "Name must be at least 2 characters long."
    elif len(raw_name) > 100:
        errors["name"] = "Name must be 100 characters or fewer."

    normalized_email = raw_email
    if not raw_email:
        errors["email"] = "Please enter your email address."
    elif len(raw_email) > 150:
        errors["email"] = "Email address must be 150 characters or fewer."
    else:
        try:
            email_info = validate_email(raw_email, check_deliverability=False)
            normalized_email = email_info.normalized.lower()
        except EmailNotValidError:
            errors["email"] = "Please enter a valid email address."

    if len(raw_company) > 150:
        errors["company"] = "Company or organisation name must be 150 characters or fewer."

    if not raw_message:
        errors["message"] = "Please enter a message."
    elif len(raw_message) < 10:
        errors["message"] = "Message must be at least 10 characters long."
    elif len(raw_message) > 3000:
        errors["message"] = "Message must be 3000 characters or fewer."

    cleaned = {
        "name": raw_name,
        "email": normalized_email,
        "company": raw_company,
        "message": raw_message,
    }
    return cleaned, errors


class SlidingWindowRateLimiter:
    """Thread-safe in-memory sliding window rate limiter keyed by client IP."""

    def __init__(self) -> None:
        self._hits: dict[str, deque[float]] = defaultdict(deque)
        self._lock = Lock()

    def allow(self, key: str, max_requests: int, window_seconds: int) -> bool:
        """Record an attempt and return True if within rate limit, False otherwise."""
        if max_requests <= 0 or window_seconds <= 0:
            return True
        now = time.monotonic()
        cutoff = now - window_seconds
        with self._lock:
            bucket = self._hits[key]
            while bucket and bucket[0] < cutoff:
                bucket.popleft()
            if len(bucket) >= max_requests:
                return False
            bucket.append(now)
            return True

    def reset(self) -> None:
        """Clear all tracked rate-limit entries (useful for tests)."""
        with self._lock:
            self._hits.clear()
