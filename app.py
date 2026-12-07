"""Flask application factory and routes for Mahizhavarthini R's Personal Portfolio."""

import csv
import hashlib
import os
from datetime import datetime, timezone
from pathlib import Path

import requests
from flask import Flask, jsonify, render_template, request, send_from_directory
from flask_wtf.csrf import CSRFError
from sqlalchemy import text
from werkzeug.exceptions import HTTPException

from ai_chat import generate_ai_reply
from config import CONFIG_MAP
from extensions import csrf, db, migrate
from models import ContactMessage
from portfolio_data import get_portfolio_data
from validators import (
    SlidingWindowRateLimiter,
    csv_safe_cell,
    validate_contact_payload,
)

rate_limiter = SlidingWindowRateLimiter()


def _resolve_client_ip() -> str:
    """Determine client IP safely, honoring Render's X-Forwarded-For header."""
    forwarded_for = request.headers.get("X-Forwarded-For", "")
    if forwarded_for:
        return forwarded_for.split(",")[0].strip()
    return request.remote_addr or "unknown"


def _save_to_csv_fallback(csv_path: Path, row_data: dict) -> None:
    """Append a contact submission safely to contacts.csv as an extra fallback."""
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    file_exists = csv_path.is_file() and csv_path.stat().st_size > 0
    with csv_path.open("a", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        if not file_exists:
            writer.writerow(["Timestamp", "Name", "Email", "Company", "Message"])
        writer.writerow(
            [
                row_data["Timestamp"],
                csv_safe_cell(row_data["Name"]),
                csv_safe_cell(row_data["Email"]),
                csv_safe_cell(row_data["Company"]),
                csv_safe_cell(row_data["Message"]),
            ]
        )


def _forward_to_google_script(script_url: str, row_data: dict) -> tuple[bool, str | None]:
    """Send contact submission JSON to Google Apps Script Web App URL."""
    if not script_url:
        return False, "GOOGLE_SCRIPT_URL is not configured."
    try:
        response = requests.post(script_url, json=row_data, timeout=8)
        if not (200 <= response.status_code < 300):
            return False, f"Apps Script returned HTTP {response.status_code}"

        content_type = (response.headers.get("Content-Type") or "").lower()
        body_text = (response.text or "").strip()
        if "text/html" in content_type or body_text.lower().startswith("<!doctype") or "<html" in body_text.lower():
            return False, "Apps Script returned an HTML login/error page instead of JSON."

        try:
            body_json = response.json()
            if isinstance(body_json, dict) and (
                str(body_json.get("status", "")).lower() == "error"
                or body_json.get("success") is False
                or body_json.get("ok") is False
            ):
                return False, str(body_json.get("message") or "Apps Script reported an error.")
        except ValueError:
            pass

        return True, None
    except requests.RequestException as exc:
        return False, type(exc).__name__


def create_app(config_name: str | None = None) -> Flask:
    """Create and configure the Flask application instance."""
    is_vercel = bool(os.environ.get("VERCEL"))
    flask_kwargs = (
        {"instance_path": "/tmp/instance", "instance_relative_config": False}
        if is_vercel
        else {"instance_relative_config": True}
    )
    app = Flask(__name__, **flask_kwargs)

    env_name = (
        config_name
        or os.environ.get("FLASK_ENV")
        or os.environ.get("APP_ENV")
        or "development"
    ).lower()
    config_cls = CONFIG_MAP.get(env_name, CONFIG_MAP["development"])
    app.config.from_object(config_cls)

    if env_name == "production" and not app.config.get("SECRET_KEY"):
        raise RuntimeError(
            "SECRET_KEY environment variable must be set when running in production."
        )

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)

    db.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)

    if is_vercel and app.config.get("SQLALCHEMY_DATABASE_URI", "").startswith("sqlite:///"):
        with app.app_context():
            db.create_all()

    _register_security_headers(app)
    _register_routes(app)
    _register_error_handlers(app)

    return app


def _register_security_headers(app: Flask) -> None:
    """Attach baseline HTTP security headers to every response."""

    @app.after_request
    def add_security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        return response


def _register_routes(app: Flask) -> None:
    """Register page, contact, AI chat, health, and resume routes."""

    @app.route("/", methods=["GET"])
    def index():
        return render_template("index.html", portfolio=get_portfolio_data())

    @app.route("/api/portfolio", methods=["GET"])
    def api_portfolio():
        """Return structured public portfolio data as JSON."""
        return jsonify({"success": True, "data": get_portfolio_data()}), 200

    @app.route("/api/health", methods=["GET"])
    def api_health():
        """Verify application readiness and database connectivity."""
        try:
            db.session.execute(text("SELECT 1"))
            return jsonify({"status": "ok", "database": "connected"}), 200
        except Exception:
            app.logger.exception("Database health check failed")
            return jsonify({"status": "error", "database": "unavailable"}), 503

    @app.route("/api/chat", methods=["POST"])
    def api_chat():
        """Answer visitor questions about Mahi's skills, projects, education & research."""
        payload = request.get_json(silent=True) or {}
        if not isinstance(payload, dict):
            return jsonify({"success": False, "reply": "Invalid request payload."}), 400

        result = generate_ai_reply(str(payload.get("message", "") or ""))
        return jsonify(result), (200 if result.get("success") else 400)

    @app.route("/contact", methods=["POST"])
    def contact():
        """Validate, store in SQLite/PostgreSQL, forward to Google Apps Script, or save to CSV fallback."""
        payload = request.get_json(silent=True)
        if payload is None:
            payload = request.form.to_dict()

        if not isinstance(payload, dict):
            return (
                jsonify({"success": False, "message": "Invalid request payload.", "errors": {}}),
                400,
            )

        # 1. Honeypot trap
        if str(payload.get("website", "") or "").strip():
            app.logger.warning("Contact honeypot triggered from %s", _resolve_client_ip())
            return (
                jsonify(
                    {
                        "success": False,
                        "message": "Submission rejected by spam protection.",
                        "errors": {},
                    }
                ),
                400,
            )

        # 2. Field validation & sanitization
        cleaned, errors = validate_contact_payload(payload)
        if errors:
            return (
                jsonify(
                    {
                        "success": False,
                        "message": "Please correct the highlighted fields.",
                        "errors": errors,
                    }
                ),
                400,
            )

        # 3. Per-IP rate limiting
        client_ip = _resolve_client_ip()
        allowed = rate_limiter.allow(
            client_ip,
            max_requests=app.config["CONTACT_RATE_LIMIT_MAX"],
            window_seconds=app.config["CONTACT_RATE_LIMIT_WINDOW_SECONDS"],
        )
        if not allowed:
            return (
                jsonify(
                    {
                        "success": False,
                        "message": "Too many messages sent recently. Please try again later.",
                        "errors": {},
                    }
                ),
                429,
            )

        subject_label = cleaned["company"] or "Portfolio Inquiry"
        submission_hash = hashlib.sha256(
            f"{cleaned['email']}|{subject_label.lower()}|{cleaned['message'].lower()}".encode(
                "utf-8"
            )
        ).hexdigest()

        # Prevent duplicate submissions with the same email, subject, and message
        existing_entry = ContactMessage.query.filter_by(
            submission_hash=submission_hash
        ).first()
        if existing_entry is not None:
            return (
                jsonify(
                    {
                        "success": False,
                        "duplicate": True,
                        "message": (
                            "This exact message has already been submitted. "
                            "Please modify your message before sending again."
                        ),
                        "errors": {},
                    }
                ),
                409,
            )

        # 4. Save to SQLAlchemy database (SQLite locally / PostgreSQL on Render)
        try:
            db_entry = ContactMessage(
                name=cleaned["name"],
                email=cleaned["email"],
                subject=subject_label[:150],
                message=cleaned["message"],
                consent_given=True,
                submission_hash=submission_hash,
                sheets_sync_status="pending",
            )
            db.session.add(db_entry)
            db.session.commit()
        except Exception:
            db.session.rollback()
            app.logger.exception("Failed to store contact message in database")
            return (
                jsonify(
                    {
                        "success": False,
                        "message": "Unable to save your message right now. Please try again later.",
                    }
                ),
                500,
            )

        submitted_at = (
            db_entry.created_at.isoformat()
            if db_entry.created_at
            else datetime.now(timezone.utc).isoformat()
        )
        row_data = {
            "Timestamp": submitted_at,
            "Submitted At": submitted_at,
            "Name": cleaned["name"],
            "Full Name": cleaned["name"],
            "Email": cleaned["email"],
            "Email Address": cleaned["email"],
            "Subject": subject_label[:150],
            "Company": cleaned["company"],
            "Message": cleaned["message"],
            "Consent": "Yes" if db_entry.consent_given else "No",
            "Submission Hash": submission_hash,
        }

        # 5. Forward to Google Apps Script if configured; otherwise record CSV fallback
        script_url = app.config.get("GOOGLE_SCRIPT_URL", "").strip()
        forwarded, forward_err = _forward_to_google_script(script_url, row_data)

        if forwarded:
            db_entry.sheets_sync_status = "synced"
            db_entry.sheets_sync_error = None
            db_entry.sheets_sync_attempts = (db_entry.sheets_sync_attempts or 0) + 1
            db_entry.sheets_synced_at = datetime.now(timezone.utc)
            db.session.commit()
            return (
                jsonify(
                    {
                        "success": True,
                        "storage": "google_sheet",
                        "sheets_synced": True,
                        "db_id": db_entry.id,
                        "message": "Message sent and saved to Google Sheets! Mahi will get back to you soon.",
                    }
                ),
                201,
            )

        db_entry.sheets_sync_status = "failed" if script_url else "pending"
        db_entry.sheets_sync_error = (forward_err or "")[:300] or None
        if script_url:
            db_entry.sheets_sync_attempts = (db_entry.sheets_sync_attempts or 0) + 1
        db.session.commit()

        try:
            _save_to_csv_fallback(Path(app.config["CONTACTS_CSV_PATH"]), row_data)
        except Exception:
            app.logger.exception("Failed to write fallback contacts.csv")

        return (
            jsonify(
                {
                    "success": True,
                    "storage": "csv_fallback",
                    "sheets_synced": False,
                    "db_id": db_entry.id,
                    "message": "Message saved safely! Mahi will get back to you soon.",
                }
            ),
            201,
        )

    @app.route("/resume/download", methods=["GET"])
    def download_resume():
        """Force-download static/files/resume.pdf as Mahizhavarthinir_Resume.pdf."""
        resume_folder = Path(app.config["RESUME_FOLDER"])
        resume_filename = app.config["RESUME_FILENAME"]
        download_name = app.config.get("RESUME_DOWNLOAD_NAME", "Mahizhavarthinir_Resume.pdf")
        target_path = resume_folder / resume_filename

        if not target_path.is_file():
            return (
                jsonify({"success": False, "message": "Resume file is currently unavailable."}),
                404,
            )

        response = send_from_directory(
            directory=str(resume_folder),
            path=resume_filename,
            as_attachment=True,
            download_name=download_name,
            mimetype="application/pdf",
        )
        response.headers["Content-Disposition"] = f'attachment; filename="{download_name}"'
        response.headers["Cache-Control"] = "no-store, max-age=0"
        response.headers["X-Content-Type-Options"] = "nosniff"
        return response


def _register_error_handlers(app: Flask) -> None:
    """Return consistent JSON errors for API/CSRF/HTTP failures."""

    @app.errorhandler(CSRFError)
    def handle_csrf_error(error):
        return (
            jsonify(
                {
                    "success": False,
                    "message": "Security token expired or invalid. Please refresh the page and try again.",
                }
            ),
            400,
        )

    @app.errorhandler(404)
    def handle_not_found(error):
        return jsonify({"success": False, "message": "Requested resource was not found."}), 404

    @app.errorhandler(405)
    def handle_method_not_allowed(error):
        return jsonify({"success": False, "message": "Method not allowed."}), 405

    @app.errorhandler(413)
    def handle_payload_too_large(error):
        return jsonify({"success": False, "message": "Request payload is too large."}), 413

    @app.errorhandler(Exception)
    def handle_unexpected_error(error):
        if isinstance(error, HTTPException):
            return jsonify({"success": False, "message": error.description}), error.code
        app.logger.exception("Unhandled application error")
        return jsonify({"success": False, "message": "An unexpected server error occurred."}), 500


app = create_app(
    "production"
    if (os.environ.get("VERCEL") and os.environ.get("SECRET_KEY"))
    else None
)

if __name__ == "__main__":
    debug_mode = os.environ.get("FLASK_ENV", "development").lower() == "development"
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=debug_mode)
