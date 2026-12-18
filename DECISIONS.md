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

## Phase 2 (documents: create, list, rename, edit, autosave)

- 2026-12-19 — Me: said "continue" after Phase 1. No changes requested. The per-page JS file split from Phase 1 was not objected to.
- 2026-12-19 — AI: the HTML sanitizer (`app/sanitize.py`) was built in Phase 2 instead of Phase 5, because Phase 2 is the first time content is stored and it should never be stored unsanitized.
- 2026-12-19 — AI: sanitizer is an allowlist of tags (`p, br, strong, b, em, i, u, h1, h2, h3, ol, ul, li`), plus the `data-list` attribute and `ql-indent-N` classes on `li`, because Quill 2 uses those to mark bullet/numbered/nested list items. Everything else is stripped.
- 2026-12-19 — AI: the editor saves `quill.root.innerHTML`. Quill's `getSemanticHTML()` was not used because, as far as the AI knows, in Quill 2.0.x it turns normal spaces into `&nbsp;`. This was not re-verified.
- 2026-12-19 — AI: Quill 2.0.3 is loaded from the jsDelivr CDN. Both CDN URLs were checked and returned 200.
- 2026-12-19 — AI: autosave waits 1 second after the last keystroke, then sends the whole document (`PUT /api/documents/{id}/content`). Status shows "Saving..." from the first keystroke and "Saved" after the server confirms. If the page is closed during the 1-second wait, a `keepalive` request sends the save.
- 2026-12-19 — AI: saving always overwrites the stored content. Last save wins, no conflict handling (as instructed by me before Phase 1).
- 2026-12-19 — AI: rename is done by editing the title box in the editor (saved on Enter or when clicking away). An empty title is rejected by the server with 400 and the old title is put back.
- 2026-12-19 — AI: title rules are trimmed, not empty, max 200 characters. Checked by hand in `clean_title` and returned as 400 with a plain message, instead of using pydantic validation, whose 422 error format is harder to show to a user.
- 2026-12-19 — AI: owner-only delete was built in this phase with a browser `confirm()` prompt.
- 2026-12-19 — AI: access check functions (`can_access`, `get_document_for_user`, `require_owner`) were added to `deps.py` now. In Phase 2 only the owner has access; Phase 3 extends `can_access` to shared users.
- 2026-12-19 — AI: SQLite returns timestamps without a timezone. `document_to_dict` adds UTC back so the browser shows the correct local time.
- 2026-12-19 — AI tested the API by hand with curl as alice and bob: create, empty title (400), save with a `<script>` tag (stripped), get, rename, list, bob getting 403 on get/save/rename/delete, missing document (404), delete. All as expected.
- 2026-12-19 — AI tried to test the pages in Chrome through a browser extension; I (the author) declined to install it. Instead the AI ran Quill 2.0.3 in headless Edge on a throwaway test page (not in the repo): built a document with headings, bold, italic, underline, bullet, nested bullet and numbered lists, passed Quill's HTML through the real sanitizer, loaded the result back into Quill, and compared. All formatting survived.
- 2026-12-19 — Bug found by that test, NOT fixed: two or more spaces in a row become one space after reload, because Quill collapses whitespace when it converts HTML back into editor content. Recorded as a known limitation.
- 2026-12-19 — Not tested: the actual app pages (`index.html`, `editor.html`, their JS) have not been opened in a real browser by the AI. They need a manual click-through by me.
