# Submission

## What is included

| Item                    | Where                                                        |
|-------------------------|--------------------------------------------------------------|
| Live application        | https://collab-docs-t070.onrender.com/ (Render free web service + Neon free Postgres) |
| Source code             | https://github.com/mohammadodat12/collab-docs                |
| Backend                 | `app/` (FastAPI + SQLAlchemy)                                |
| Frontend                | `app/static/` (plain HTML, CSS, JavaScript; Quill from a CDN)|
| Automated tests         | `tests/` (41 pytest tests)                                   |
| Setup and run guide     | `README.md`                                                  |
| Architecture note       | `ARCHITECTURE.md`                                            |
| Decision log            | `DECISIONS.md`                                               |
| AI workflow note        | `AI_WORKFLOW.md`                                             |
| Video walkthrough       | https://www.loom.com/share/caf3e2d3d26f40a4a0d117f8dcc018ba (also in `VIDEO_URL.txt`) |

Seeded users: `alice`, `bob`, `carol` (no passwords). Pick one on the login screen.
To review sharing, log in as two users at once: one in a normal window and one in
a private window.

### Google Drive folder contents

| File or folder             | What it is                                            |
|----------------------------|-------------------------------------------------------|
| `README.md`                | Local setup, run and test instructions                |
| `ARCHITECTURE.md`          | Architecture note: priorities, cuts, limitations      |
| `AI_WORKFLOW.md`           | AI workflow note                                      |
| `SUBMISSION.md`            | This file                                             |
| `DECISIONS.md`             | Dated decision log                                    |
| `VIDEO_URL.txt`            | Walkthrough video URL and live URL                    |
| `source/`                  | The full source code, ready to browse                 |
| `collab-docs-source.zip`   | The same source code as one download                  |

No screenshots are included, because the live site needs no setup.

## What works

Each requirement, and how it was checked.

| # | Requirement | Status | Checked by |
|---|-------------|--------|------------|
| 1 | Create, rename, edit, save, reopen documents; autosave with "Saving..." / "Saved" | Works | pytest (API); autosave status by hand in the browser |
| 2 | Bold, italic, underline, headings, bulleted and numbered lists; formatting survives reload | Works | pytest (stored HTML is unchanged); Quill round trip in a headless browser; by hand |
| 3 | Upload `.txt` and `.md` up to 1 MB as new documents; supported types shown in the UI; other files rejected with a clear message | Works | pytest (14 upload tests); by hand |
| 4 | Three seeded users, login by picking a user, session in a signed cookie | Works | by hand with curl (including a forged cookie being rejected); used by every pytest test |
| 5 | One owner per document; owner can share and remove access; shared users can view and edit only; separate "My documents" and "Shared with me" lists | Works | pytest (16 access tests); by hand |
| 6 | Access control on the server for every endpoint; no access gives 403 | Works | pytest |
| 7 | Validation: empty titles, missing documents, bad uploads, sharing with an unknown user, sharing with yourself | Works | pytest |
| 8 | Stored HTML is sanitized | Works | pytest (scripts, event handlers, `javascript:` links, images removed) |

Also included, agreed during the work: owner-only delete with a confirmation prompt,
and rejecting empty uploaded files.

The app was also run against the production Postgres database (Neon) and the
create, save, share and delete flow was checked there with curl.

Run the tests with `pytest`. Result at submission: **41 passed**.

## What is incomplete or limited

- **No conflict handling.** Two users editing the same document at the same time
  overwrite each other; the last save wins. This was a deliberate scope decision.
- **No live updates.** A user sees another user's changes only after reloading the page.
- **Repeated spaces collapse** to a single space after a reload.
- **Markdown import is partial:** links, code, block quotes and tables become plain
  text, and images are dropped.
- **No automated browser tests.** The JavaScript is covered only by manual checks.
- **Free hosting sleeps:** the first load after a quiet period takes about a minute.

The full list, with reasons and what would come next, is in `ARCHITECTURE.md`.

## Out of scope (not built)

Real-time collaboration, comments, version history, PDF export, real
authentication, and role levels beyond owner and editor.
