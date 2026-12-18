# Collab Docs

A lightweight collaborative document editor, in the style of a very small Google Docs.
You can create rich-text documents, upload text files as documents, and share
documents with other users.

- **Live URL:** https://collab-docs-t070.onrender.com/
- **Source:** https://github.com/mohammadodat12/collab-docs

The live site runs on a free plan that goes to sleep when unused. The first page
load after a quiet period can take about a minute.

## Seeded users

There is no signup and there are no passwords. Pick one of three users on the login screen:

| Username |
|----------|
| alice    |
| bob      |
| carol    |

To try sharing, log in as two users at the same time: one in a normal browser
window and one in a private/incognito window.

## Features

- Create, rename, edit, delete and reopen documents.
- Autosave, with a visible "Saving..." / "Saved" status.
- Rich text: bold, italic, underline, headings (levels 1-3), bulleted and numbered lists.
- Upload a file to create a new document (see below).
- Share a document with another user, and remove access again.
- The document list is split into "My documents" and "Shared with me".
- Access is checked on the server for every request. A user without access gets a 403.
- Stored HTML is sanitized, so a document cannot run scripts.

### Who can do what

| Action               | Owner | Shared user | Anyone else |
|----------------------|-------|-------------|-------------|
| Open and edit text   | yes   | yes         | no (403)    |
| Rename               | yes   | no (403)    | no (403)    |
| Delete               | yes   | no (403)    | no (403)    |
| Share / remove access| yes   | no (403)    | no (403)    |

## Supported file types for upload

| Type   | What happens                                                        |
|--------|---------------------------------------------------------------------|
| `.txt` | Each line becomes a paragraph.                                      |
| `.md`  | Markdown is converted to formatted text (headings, bold, italic, lists). |

- Maximum size: **1 MB**.
- Files must be UTF-8 text.
- Any other file type, an empty file, or a file that is too large is rejected with an error message.

## Local setup

Requirements: Python 3.10 or newer.

Windows (PowerShell):

```powershell
git clone https://github.com/mohammadodat12/collab-docs.git
cd collab-docs
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

macOS / Linux:

```bash
git clone https://github.com/mohammadodat12/collab-docs.git
cd collab-docs
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000.

With no configuration the app creates a local SQLite file, `collab_docs.db`, and
adds the three users on first start. To start fresh, stop the server and delete that file.

## Run the tests

```bash
pytest
```

The tests use their own temporary database and do not touch `collab_docs.db`.

## Configuration

Both settings are environment variables and both have a default for local development.

| Variable       | Purpose                              | Default (local only)              |
|----------------|--------------------------------------|-----------------------------------|
| `DATABASE_URL` | Database connection string           | `sqlite:///./collab_docs.db`      |
| `SECRET_KEY`   | Signs the session cookie             | a fixed development value         |

In production both must be set. No secrets are stored in the repository.

## Deployment

The live site is one web service on Render (free plan) with a Postgres database
on Neon (free plan).

- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- Environment variables: `DATABASE_URL` (the Neon connection string) and `SECRET_KEY` (a long random value)
- Python version: 3.10, set by the `.python-version` file

The tables and the three users are created automatically on first start.

## Project layout

```
app/
  main.py          app setup, session cookie, pages
  database.py      database connection
  models.py        the three tables: users, documents, shares
  seed.py          creates alice, bob and carol
  deps.py          current user and access checks
  sanitize.py      HTML allowlist
  upload.py        turns .txt / .md files into HTML
  routes_auth.py   login, logout
  routes_docs.py   documents and upload
  routes_share.py  sharing
  static/          HTML, CSS and JavaScript (Quill is loaded from a CDN)
tests/             pytest tests
```

## Other documents

- [ARCHITECTURE.md](ARCHITECTURE.md): design, priorities, what was cut, known limitations.
- [SUBMISSION.md](SUBMISSION.md): what is included, what works, what is incomplete.
- [DECISIONS.md](DECISIONS.md): dated log of design choices, bugs and changes.
- [AI_WORKFLOW.md](AI_WORKFLOW.md): how AI tools were used in this project.
