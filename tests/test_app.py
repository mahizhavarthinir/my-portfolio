"""Comprehensive automated test suite for Mahizhavarthini R's Portfolio."""

import csv
import re
from pathlib import Path
import pytest

from app import create_app, rate_limiter
from config import normalize_database_url
from extensions import db
from models import ContactMessage


@pytest.fixture()
def app(tmp_path):
    """Create a fresh isolated Flask app with in-memory DB & temp contacts.csv."""
    rate_limiter.reset()
    application = create_app("testing")
    application.config["CONTACTS_CSV_PATH"] = str(tmp_path / "contacts.csv")
    with application.app_context():
        db.create_all()
    yield application
    with application.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


def _extract_csrf_token(html: str) -> str:
    match = re.search(r'<meta name="csrf-token" content="([^"]+)"', html)
    assert match, "CSRF meta tag not found in rendered HTML"
    return match.group(1)


def test_homepage_contains_verified_info_skills_projects_and_sections(client):
    response = client.get("/")
    assert response.status_code == 200
    html = response.get_data(as_text=True)

    for section_id in [
        'id="home"',
        'id="about"',
        'id="skills"',
        'id="projects"',
        'id="research"',
        'id="education"',
        'id="contact"',
    ]:
        assert section_id in html

    assert 'id="gallery"' not in html
    assert "[Your Full Name]" not in html

    assert "Mahizhavarthini R" in html
    assert "Full Stack Developer" in html
    assert "B.Tech Artificial Intelligence and Data Science" in html
    assert "Sri Shakthi Institute of Engineering and Technology" in html
    assert "mahizhavarthinir@gmail.com" in html

    for skill in ["Python", "Java", "HTML", "CSS", "JavaScript", "SQL"]:
        assert skill in html

    for project_title in [
        "AI Job Automation System",
        "Shopfloor Tracking &amp; Costing System",
        "ProLet AI",
        "Chat-Ollama",
        "AI Research Assistant",
        "Predictive Maintenance using Machine Learning",
    ]:
        assert project_title in html

    assert "https://github.com/mahizhavarthinir/my-portfolio" in html
    assert "mahizhavarthinir-github" not in html
    assert "https://github.com/mahizhavarthinir/job-automation-system" in html
    assert "https://github.com/crickamal227-pixel/PROLET" in html
    assert "https://github.com/mahizhavarthinir/Chat-Ollama-LLM-Assistant" in html

    assert 'id="systemPreloader"' in html
    assert 'id="heroCanvas"' in html
    assert 'id="projectsCarouselViewport"' in html
    assert 'id="commandPalette"' in html
    assert 'id="aiChatWidget"' in html

    for img_path in [
        "/static/images/project-predictive.jpg",
        "/static/images/project-ai-research.jpg",
        "/static/images/project-shopfloor.jpg",
        "/static/images/project-prolet-ai.jpg",
        "/static/images/project-job-automation.jpg",
        "/static/images/project-chat-ollama.svg",
        "/static/images/portfolio-intro-poster.jpg",
    ]:
        assert img_path in html
        assert client.get(img_path).status_code == 200

    assert 'id="heroIntroVideo"' in html
    assert "/static/videos/portfolio-intro.mp4" in html
    video_res = client.get("/static/videos/portfolio-intro.mp4")
    assert video_res.status_code == 200
    assert video_res.data[:8].endswith(b"ftyp")


def test_theme_palette_uses_charcoal_aurora_green_and_crimson_red():
    css = Path("static/css/style.css").read_text(encoding="utf-8")
    assert "#0B0D10" in css
    assert "#14181F" in css
    assert "#10D992" in css
    assert "#DC263E" in css
    assert "#F4F5F7" in css


def test_api_health_and_portfolio(client):
    health = client.get("/api/health")
    assert health.status_code == 200
    assert health.get_json() == {"status": "ok", "database": "connected"}

    portfolio = client.get("/api/portfolio")
    assert portfolio.status_code == 200
    assert portfolio.get_json()["success"] is True


def test_resume_download_serves_pdf(client):
    res = client.get("/resume/download")
    assert res.status_code == 200
    assert "application/pdf" in res.content_type
    disposition = res.headers.get("Content-Disposition", "")
    assert "attachment" in disposition
    assert "Mahizhavarthinir_Resume.pdf" in disposition
    assert "no-store" in res.headers.get("Cache-Control", "")
    assert res.data.startswith(b"%PDF-")


def test_contact_validation_honeypot_and_csrf(client):
    no_csrf = client.post(
        "/contact",
        json={"name": "Asha", "email": "asha@example.com", "message": "Hello from test suite!"},
    )
    assert no_csrf.status_code == 400

    html = client.get("/").get_data(as_text=True)
    csrf_token = _extract_csrf_token(html)

    hp_res = client.post(
        "/contact",
        headers={"X-CSRFToken": csrf_token},
        json={
            "name": "Bot",
            "email": "bot@example.com",
            "message": "Bot message triggering honeypot.",
            "website": "https://spam.example",
        },
    )
    assert hp_res.status_code == 400

    bad_res = client.post(
        "/contact",
        headers={"X-CSRFToken": csrf_token},
        json={"name": " ", "email": "not-email", "message": "short"},
    )
    assert bad_res.status_code == 400
    assert set(bad_res.get_json()["errors"].keys()) == {"name", "email", "message"}


def test_contact_stores_in_db_forwards_to_google_script_and_falls_back_to_csv(app, client, monkeypatch):
    html = client.get("/").get_data(as_text=True)
    csrf_token = _extract_csrf_token(html)

    captured = {}

    class FakeResp:
        status_code = 200
        headers = {"Content-Type": "application/json"}
        text = '{"status": "success"}'

        def json(self):
            return {"status": "success"}

    def fake_post(url, json=None, timeout=8):
        captured["url"] = url
        captured["json"] = json
        return FakeResp()

    app.config["GOOGLE_SCRIPT_URL"] = "https://script.google.com/macros/s/fake/exec"
    monkeypatch.setattr("app.requests.post", fake_post)

    res_ok = client.post(
        "/contact",
        headers={"X-CSRFToken": csrf_token},
        json={
            "name": "<b>Ananya</b>",
            "email": "Ananya@Example.com",
            "company": "AI Lab",
            "message": "Interested in collaborating on multi-agent AI.",
        },
    )
    assert res_ok.status_code == 201
    assert res_ok.get_json()["storage"] == "google_sheet"
    assert captured["json"]["Name"] == "Ananya"
    assert captured["json"]["Full Name"] == "Ananya"
    assert captured["json"]["Email Address"] == "ananya@example.com"
    assert captured["json"]["Subject"] == "AI Lab"
    assert captured["json"]["Consent"] == "Yes"
    assert "Submission Hash" in captured["json"]

    # Case 1b: Exact duplicate submission must be rejected (409) without duplicating DB/Sheet rows
    res_dup = client.post(
        "/contact",
        headers={"X-CSRFToken": csrf_token},
        json={
            "name": "Ananya",
            "email": "ananya@example.com",
            "company": "AI Lab",
            "message": "Interested in collaborating on multi-agent AI.",
        },
    )
    assert res_dup.status_code == 409
    assert res_dup.get_json()["duplicate"] is True

    # Case 2: Apps Script fails -> still persisted in DB + written to contacts.csv
    monkeypatch.setattr("app._forward_to_google_script", lambda _u, _d: (False, "NetworkError"))

    res_csv = client.post(
        "/contact",
        headers={"X-CSRFToken": csrf_token},
        json={
            "name": "=Vikram",
            "email": "vikram@example.com",
            "company": "",
            "message": "<script>x</script>Testing DB + CSV fallback persistence.",
        },
    )
    assert res_csv.status_code == 201
    assert res_csv.get_json()["storage"] == "csv_fallback"

    with app.app_context():
        rows_db = ContactMessage.query.order_by(ContactMessage.id.asc()).all()
        assert len(rows_db) == 2
        assert rows_db[0].name == "Ananya"
        assert rows_db[0].sheets_sync_status == "synced"
        assert rows_db[1].name == "=Vikram"
        assert rows_db[1].sheets_sync_status == "failed"
        assert "<script>" not in rows_db[1].message

    csv_path = Path(app.config["CONTACTS_CSV_PATH"])
    assert csv_path.is_file()
    rows_csv = list(csv.reader(csv_path.open("r", encoding="utf-8")))
    assert rows_csv[0] == ["Timestamp", "Name", "Email", "Company", "Message"]
    assert rows_csv[1][1] == "'=Vikram"


def test_contact_rate_limiting(app, client):
    app.config["CONTACT_RATE_LIMIT_MAX"] = 2
    html = client.get("/").get_data(as_text=True)
    csrf_token = _extract_csrf_token(html)

    for i in range(2):
        r = client.post(
            "/contact",
            headers={"X-CSRFToken": csrf_token},
            json={"name": f"User {i}", "email": f"u{i}@example.com", "message": f"Valid message number {i}."},
        )
        assert r.status_code == 201

    r3 = client.post(
        "/contact",
        headers={"X-CSRFToken": csrf_token},
        json={"name": "User 3", "email": "u3@example.com", "message": "Third message hits rate limit."},
    )
    assert r3.status_code == 429


def test_ai_chat_knowledge_and_fallback(client):
    html = client.get("/").get_data(as_text=True)
    csrf_token = _extract_csrf_token(html)

    for msg, expected_intent in [
        ("Show projects", "projects"),
        ("What are your skills?", "skills"),
        ("Research work", "research"),
        ("Tell me about your education", "education"),
    ]:
        res = client.post("/api/chat", headers={"X-CSRFToken": csrf_token}, json={"message": msg})
        assert res.status_code == 200
        body = res.get_json()
        assert body["success"] is True
        assert body["intent"] == expected_intent

    fallback = client.post(
        "/api/chat",
        headers={"X-CSRFToken": csrf_token},
        json={"message": "What is the weather on Mars?"},
    )
    assert fallback.status_code == 200
    assert fallback.get_json()["reply"] == "I can tell you about my projects, skills, education or research."


def test_production_database_url_normalization_and_secret_guard(monkeypatch):
    assert normalize_database_url("postgres://u:p@h:5432/db") == "postgresql://u:p@h:5432/db"
    import config

    monkeypatch.setattr(config.ProductionConfig, "SECRET_KEY", "")
    with pytest.raises(RuntimeError):
        create_app("production")

    monkeypatch.setattr(config.ProductionConfig, "SECRET_KEY", "prod-test-key")
    prod_app = create_app("production")
    assert prod_app.config["DEBUG"] is False
    assert prod_app.config["SESSION_COOKIE_SECURE"] is True
