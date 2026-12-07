# Mahizhavarthini R — Full Stack Developer Portfolio

## 1. Project Introduction

A full-stack personal portfolio web application built for the **Thiranex Full Stack Development Internship**, showcasing **Mahizhavarthini R** (*Full Stack Developer*, *B.Tech Artificial Intelligence and Data Science*, *Sri Shakthi Institute of Engineering and Technology*).

---

## 2. Features

- **Charcoal Black, Aurora Green & Crimson Red UI** with Light Mode toggle (`localStorage` persisted) and responsive layout for desktop, tablet, and mobile.
- **Interactive Motion & Controls**:
  - `0%` → `100%` system initialization preloader
  - Interactive hero particle `<canvas>` (pauses automatically when tab is hidden) & cycling display headline
  - `Ctrl+K` Command Palette for keyboard navigation and theme switching
  - Animated Core Execution Root Map & headline stat counters
  - Filterable Technical Skills (`Python`, `Java`, `HTML`, `CSS`, `JavaScript`, `SQL`, frameworks, databases/models, tools, core AI)
  - Filterable 6-card Projects grid (`All`, `AI-ML`, `Full-Stack`, `Local-LLM`)
  - Research & Published Work section (IJRPR publications)
  - Self-drawing Education vertical timeline
- **Resume Download**: `/resume/download` serves `static/files/resume.pdf` as an attachment.
- **Full-Stack Contact Pipeline (`/contact`)**:
  - Client-side & Flask backend validation, CSRF protection, honeypot spam trap, and per-IP rate limiting.
  - Stores every inquiry in **SQLite** (local) / **PostgreSQL** (Render production) via SQLAlchemy (`ContactMessage`).
  - Forwards submissions to **Google Sheets** via Google Apps Script (`GOOGLE_SCRIPT_URL`), with automatic `contacts.csv` fallback when unconfigured or unreachable.
- **Ask Mahi's AI (`/api/chat`)**: Floating chat widget backed by `knowledge_base.json` with a modular extension hook for external LLM APIs.

---

## 3. Technologies Used

- **Frontend**: HTML5, CSS3, Vanilla JavaScript (ES6+)
- **Backend**: Python 3.11+, Flask, Flask-SQLAlchemy, Flask-Migrate, Flask-WTF, Gunicorn, Requests
- **Database**: SQLite (local development), PostgreSQL + `psycopg2-binary` (production)
- **Contact Integration**: Google Apps Script Web App (`GOOGLE_SCRIPT_URL`) + `contacts.csv` fallback
- **Testing**: Pytest

---

## 4. Project Folder Structure

```text
personal portfolio/
├── app.py                  # Flask application factory (create_app) & HTTP routes
├── ai_chat.py              # "Ask Mahi's AI" chat engine & LLM extension hook
├── config.py               # Development, Production & Testing configuration
├── extensions.py           # Shared SQLAlchemy, Migrate, and CSRFProtect instances
├── models.py               # ContactMessage SQLAlchemy model
├── portfolio_data.py       # Verified profile, skills, projects, research & education data
├── validators.py           # Sanitization, validation, CSV formula guard & rate limiter
├── knowledge_base.json     # Verified portfolio Q&A knowledge base
├── requirements.txt        # Python dependencies
├── Procfile                # Render Gunicorn start command
├── pytest.ini              # Pytest configuration
├── .env.example            # Example environment variables template
├── .gitignore              # Git ignore rules (.env, .venv, *.db, contacts.csv)
├── README.md               # Project & deployment documentation
├── templates/
│   └── index.html          # Main responsive portfolio page
├── static/
│   ├── css/style.css       # Dark navy/purple & light theme styles
│   ├── js/script.js        # Preloader, canvas, filters, Ctrl+K, Contact & AI chat JS
│   ├── images/             # Profile portrait & project SVG illustrations
│   └── files/resume.pdf    # Downloadable PDF resume (replace placeholder with real CV)
├── migrations/             # Alembic / Flask-Migrate schema migrations
└── tests/
    └── test_app.py         # Automated backend, DB, security & route tests
```

---

## 5. Local Installation Instructions

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Generate a `SECRET_KEY` and add it to `.env`:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

---

## 6. How to Run the Flask Application

1. Apply database migrations (creates `instance/portfolio.db` locally):
   ```powershell
   flask --app app.py db upgrade
   ```
2. Start the development server:
   ```powershell
   python app.py
   ```
3. Open **http://127.0.0.1:5000** in your browser.
4. Run automated tests:
   ```powershell
   pytest -v
   ```

---

## 7. Database Configuration

- **Local Development (SQLite)**: If `DATABASE_URL` is omitted or set to `sqlite:///portfolio.db`, SQLAlchemy stores contact messages in `instance/portfolio.db`.
- **Production (Render PostgreSQL)**: Set `DATABASE_URL` to your Render PostgreSQL URL. `normalize_database_url()` in `config.py` automatically converts `postgres://` to `postgresql://` for SQLAlchemy 2.x compatibility and enables `pool_pre_ping`.
- **Schema Migrations**: Run `flask --app app.py db upgrade` before starting the server so the `contact_messages` table exists.

---

## 8. Google Apps Script Configuration

1. Open [Google Sheets](https://sheets.google.com) and create a spreadsheet with Row 1 headers:  
   `Timestamp` | `Full Name` | `Email Address` | `Subject` | `Message` | `Consent`
2. Go to **Extensions > Apps Script**, replace starter code with:

```javascript
function doPost(e) {
  try {
    var sheet = SpreadsheetApp.getActiveSpreadsheet().getActiveSheet();
    var data = JSON.parse(e.postData.contents || "{}");

    sheet.appendRow([
      data["Submitted At"] || data.Timestamp || new Date().toISOString(),
      data["Full Name"] || data.Name || "",
      data["Email Address"] || data.Email || "",
      data.Subject || data.Company || "Portfolio Inquiry",
      data.Message || "",
      data.Consent || "Yes"
    ]);

    return ContentService
      .createTextOutput(JSON.stringify({ status: "success" }))
      .setMimeType(ContentService.MimeType.JSON);
  } catch (err) {
    return ContentService
      .createTextOutput(JSON.stringify({ status: "error", message: err.toString() }))
      .setMimeType(ContentService.MimeType.JSON);
  }
}
```

3. Click **Deploy > New deployment > Web app**:
   - **Execute as**: `Me`
   - **Who has access**: `Anyone`
4. Copy the generated Web App URL into `.env` (or Render Environment Variables) as `GOOGLE_SCRIPT_URL`.
5. If `GOOGLE_SCRIPT_URL` is unset or unreachable, messages are still preserved in the SQLAlchemy database and written to `contacts.csv` locally.

---

## 9. Render Deployment Instructions

1. Push this repository to GitHub (`.env`, `.venv/`, `instance/`, `*.db`, and `contacts.csv` are excluded by `.gitignore`).
2. In Render, create a **PostgreSQL** database (`New + -> PostgreSQL`) and copy its **Internal Database URL**.
3. Create a **Web Service** (`New + -> Web Service`) connected to your GitHub repo:
   - **Runtime**: `Python 3`
   - **Build Command**:
     ```bash
     pip install -r requirements.txt && flask --app app.py db upgrade
     ```
   - **Start Command** (matches `Procfile`):
     ```bash
     gunicorn "app:create_app()" --bind 0.0.0.0:$PORT --workers 2 --threads 4 --timeout 60
     ```
4. Add the required Environment Variables in Render, deploy, and verify `https://<your-app>.onrender.com/api/health` returns `{"status": "ok", "database": "connected"}`.

---

## 10. Environment Variables Required

| Variable | Required | Description |
|---|---|---|
| `FLASK_ENV` | Yes (`production` on Render) | Selects `DevelopmentConfig` or `ProductionConfig` |
| `SECRET_KEY` | Yes in production | Long random secret string for sessions & CSRF |
| `DATABASE_URL` | Yes on Render | PostgreSQL URL (defaults to local SQLite if omitted) |
| `GOOGLE_SCRIPT_URL` | Recommended | Google Apps Script Web App URL for Google Sheets sync |
| `CONTACT_RATE_LIMIT_MAX` | Optional (default `5`) | Max contact submissions per window per IP |
| `CONTACT_RATE_LIMIT_WINDOW_SECONDS` | Optional (default `600`) | Rate-limit window in seconds |
| `LLM_PROVIDER` / `LLM_API_KEY` | Optional | Extension variables for external LLM chat backend |
