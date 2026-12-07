"""SQLAlchemy database models."""

from datetime import datetime, timezone
from extensions import db


class ContactMessage(db.Model):
    """Persisted contact form inquiry with Google Sheets synchronization metadata."""

    __tablename__ = "contact_messages"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), nullable=False, index=True)
    subject = db.Column(db.String(150), nullable=False)
    message = db.Column(db.Text, nullable=False)
    consent_given = db.Column(db.Boolean, nullable=False, default=True)
    submission_hash = db.Column(db.String(64), nullable=False, index=True)

    is_read = db.Column(db.Boolean, nullable=False, default=False, index=True)
    status = db.Column(db.String(32), nullable=False, default="new")

    sheets_sync_status = db.Column(
        db.String(24), nullable=False, default="pending", index=True
    )
    sheets_sync_error = db.Column(db.String(300), nullable=True)
    sheets_sync_attempts = db.Column(db.Integer, nullable=False, default=0)
    sheets_synced_at = db.Column(db.DateTime(timezone=True), nullable=True)

    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        index=True,
    )

    def to_dict(self) -> dict:
        """Return a safe public JSON-serializable summary."""
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "subject": self.subject,
            "status": self.status,
            "sheets_sync_status": self.sheets_sync_status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    def to_admin_dict(self) -> dict:
        """Return full message record for authenticated admin endpoints."""
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "subject": self.subject,
            "message": self.message,
            "consent_given": self.consent_given,
            "is_read": self.is_read,
            "status": self.status,
            "sheets_sync_status": self.sheets_sync_status,
            "sheets_sync_error": self.sheets_sync_error,
            "sheets_sync_attempts": self.sheets_sync_attempts,
            "sheets_synced_at": (
                self.sheets_synced_at.isoformat() if self.sheets_synced_at else None
            ),
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    def __repr__(self) -> str:
        return f"<ContactMessage id={self.id} email={self.email!r} sync={self.sheets_sync_status!r}>"
