# Decisions log

A factual, dated log of design choices, bugs, and changes requested by me (the author).
"AI" means the coding assistant (Claude Code). "Me" means the project author.

## Before Phase 1 (planning)

- 2026-12-18 — Me: fixed the stack up front: FastAPI + SQLAlchemy, SQLite locally and Postgres in production via `DATABASE_URL`, plain HTML/CSS/JS with Quill from a CDN, pytest. No React, no build step.
- 2026-12-18 — AI proposed the file structure and a three-table data model (`users`, `documents`, `shares`). Me: approved.
- 2026-12-18 — AI proposed storing document content as Quill's HTML instead of Quill's Delta JSON, because the requirement is to sanitize stored HTML and HTML is simpler to explain. Me: approved as part of the plan.
- 2026-12-18 — AI proposed `nh3` for HTML sanitizing instead of `bleach`, because `bleach` is deprecated. Me: approved as part of the plan.
- 2026-12-18 — AI proposed Starlette `SessionMiddleware` for the signed session cookie. Me: approved as part of the plan.
- 2026-12-18 — AI asked whether `.md` uploads should be converted to formatted text. Me: yes, convert with the `markdown` package, then sanitize like any other content.
- 2026-12-18 — AI pointed out that "delete" was not in the feature list although the sharing rules mention it. Me: yes, add owner-only delete with a confirmation prompt in the UI.
- 2026-12-18 — AI first created the project folder on the Desktop, which is inside OneDrive, and warned that OneDrive sync can lock the SQLite file. Me: move the project to `C:\Users\mohmm\collab-docs`.
- 2026-12-18 — Me: added three instructions. (1) Use git from the start, with a `.gitignore` for the virtual environment, SQLite file, `__pycache__`, and `.env`; commit at the end of each phase. (2) Two users editing the same document: last save wins, no conflict handling; list it as a known limitation. (3) `SECRET_KEY` and `DATABASE_URL` come from environment variables with a local development default; no secrets committed.

## Phase 1 (skeleton, models, seeded users, login)

- 2026-12-19 — AI: all three tables are created in Phase 1 even though `documents` and `shares` are not used until Phases 2 and 3, so the schema does not change mid-project.
- 2026-12-19 — AI: tables are created with `Base.metadata.create_all` at startup. No migration tool (Alembic), to keep the project small.
- 2026-12-19 — AI: seeded users are inserted at startup only if missing, so restarting the app does not duplicate them.
- 2026-12-19 — AI: login is `POST /api/login` with a username. The session cookie stores only the user id. The cookie is signed, not encrypted.
- 2026-12-19 — AI: `database.py` rewrites a `postgres://` URL to `postgresql://`, because some hosts provide the first form and SQLAlchemy only accepts the second.
- 2026-12-19 — AI: changed the planned single `app.js` into one small JS file per page (`login.js`, `index.js`) plus a shared `common.js` with the fetch helper. This differs from the approved file structure. Not yet reviewed by me.
- 2026-12-19 — AI: dependency versions are pinned in `requirements.txt` to the versions installed on 2026-12-19. All dependencies for later phases (nh3, markdown, python-multipart, psycopg2-binary, pytest, httpx) were installed now in one step.
- 2026-12-19 — AI: could not delete the empty Desktop folder `C:\Users\mohmm\OneDrive\Desktop\collab-docs` (Windows answered "insufficient access rights", twice). It is empty and has to be deleted by hand.
- 2026-12-19 — AI tested Phase 1 by hand with curl: user list, 401 without login, redirect from `/` to `/login`, 404 for unknown user, login, `/api/me`, logout, and a forged cookie being rejected with 401. All behaved as expected. No automated tests yet (planned for Phases 3 and 4).
