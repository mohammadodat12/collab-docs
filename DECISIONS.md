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

## Phase 3 (sharing, access control, tests)

- 2026-12-19 — Me: said "continue" after Phase 2. No changes requested. I did not ask for the double-space limitation to be fixed.
- 2026-12-19 — AI: access is decided in one function, `can_access` in `deps.py`: the owner, or a user with a row in `shares`. Every document and share endpoint calls `get_document_for_user` first (404 if missing, 403 if no access); owner-only actions then call `require_owner`.
- 2026-12-19 — AI: a user with no access gets 403, not 404. This follows the requirement, but it does reveal that a document id exists.
- 2026-12-19 — AI: sharing endpoints are `GET/POST /api/documents/{id}/shares` and `DELETE /api/documents/{id}/shares/{user_id}`, all owner-only. A shared user cannot even see the list of who else has access.
- 2026-12-19 — AI: share validation: empty username 400, unknown user 404, sharing with yourself 400, sharing twice with the same user 400.
- 2026-12-19 — AI: the share UI is a text box for a username rather than a dropdown, so the "user does not exist" error can actually be reached from the UI. The panel lists the three usernames as a hint.
- 2026-12-19 — AI: for a shared user the title box is read-only and the share panel is hidden. This is only for convenience; the server rejects those actions with 403 regardless.
- 2026-12-19 — AI: added `share.js` for the share panel (one more per-page JS file).
- 2026-12-19 — AI: tests use a temporary SQLite file, set through `DATABASE_URL` before the app is imported. Tables are dropped and recreated before every test. Each simulated user is a separate `TestClient` with its own cookies.
- 2026-12-19 — Bug: `pytest` 9.2.0 crashed at startup on this machine (Python 3.10.0) with `AttributeError: 'NodeId' object has no attribute '_str_cache'`, even in an empty folder with no tests, so it is not caused by this project. Cause not investigated. Worked around by pinning `pytest==8.4.2`.
- 2026-12-19 — Bug (AI's own): a scripted edit to `editor.js` failed because the text it searched for appeared twice in the file; nothing was changed by the failed edit, and it was redone with a more specific match.
- 2026-12-19 — Test result: 27 tests pass (16 in `test_access.py`, 11 in `test_documents.py`). Two deprecation warnings come from the libraries (FastAPI telemetry import; Starlette says `httpx` for the test client is deprecated in favour of `httpx2`). Not acted on.
- 2026-12-19 — Not tested: the sharing UI (share panel, "Shared with me" list, read-only title) has not been opened in a real browser by the AI. JS files were only syntax-checked with `node --check`.

## Trial deployment (before Phase 4)

- 2026-12-19 — Me: asked for a trial deployment before Phase 4, earlier than the planned Phase 6. I chose the hosts: Render free web service plus Neon free Postgres, with Python pinned to 3.10 on Render to match my local 3.10.0.
- 2026-12-19 — AI checked the free tier limits on the providers' own sites on 2026-12-19. Render free web service: sleeps after 15 minutes without traffic, about a minute to wake, 750 instance hours per month per workspace, 512 MB RAM, may restart at any time. Neon free: 100 compute-hours and 1 GB storage per project, compute suspends after 5 minutes idle and cannot be kept on. The search did not return an official Render statement about the free disk being wiped; the app stores nothing on Render's disk (all data is in Neon), so it does not depend on that.
- 2026-12-19 — AI: added `.python-version` containing `3.10`. Render's docs say this file may omit the patch number, while the `PYTHON_VERSION` environment variable needs a full version. Render will therefore use the latest 3.10.x, not exactly 3.10.0.
- 2026-12-19 — AI: added `pool_pre_ping=True` to the SQLAlchemy engine, because Neon drops idle connections when it suspends and the next request would otherwise fail.
- 2026-12-19 — AI: no `render.yaml` blueprint. The build and start commands are entered by hand in the Render dashboard, to keep the number of config files small.
- 2026-12-19 — Not tested: the app has never been run against Postgres by the AI (no Postgres on this machine). The trial deployment is the first Postgres run.
- 2026-12-19 — Me: my first `git remote add` failed because I ran it from my home folder instead of the project folder. The AI tried to add the remote and push for me; that action was blocked by its permission system, so I do the push myself.
- 2026-12-19 — Me: I created the Neon project myself (`royal-queen-48027172`) and asked the AI to set up Neon by following Neon's official agent instructions (https://neon.com/get-started/prompt.md).
- 2026-12-19 — AI: installed the Neon CLI globally (`npm i -g neon`, version 9.21.0). I approved the Neon sign-in in my browser. The AI then ran `neon init` to link the repo to my project.
- 2026-12-19 — AI: deviated from Neon's instructions by passing `--no-config` to `neon init`. The default would have added a `neon.ts` file and npm packages, which are for JavaScript apps. The AI announced this before running it; I had not replied when it ran.
- 2026-12-19 — Result of `neon init`: wrote the connection strings to `.env.local`, wrote a `.neon` link file, added both to `.gitignore`, and installed a "neon-postgres" plugin for Claude Code at user level (outside this repo). No secrets are in git.
- 2026-12-19 — AI: the app does not read `.env.local` by itself (no dotenv library). Locally it still uses SQLite unless `DATABASE_URL` is set in the shell. On Render the value is entered as an environment variable.
- 2026-12-19 — First Postgres test: the AI ran the app locally against the Neon database and checked with curl: tables created, three users seeded, create document, save (script tag stripped), 403 for bob before sharing, share, bob opens it and sees it under "shared", delete. All worked. The test document was deleted afterwards; the three seeded users remain in the Neon database.
- 2026-12-19 — Me: deployed the app on Render with the Neon database and reported that it is live. I filled in the Render form myself; the AI told me which values to use (the pooled `DATABASE_URL` without quotes, and Render's "Generate" button for `SECRET_KEY`).
- 2026-12-19 — Me: I pasted a screenshot of `.env.local` into the AI chat, which showed the database password. The AI warned me not to show that file in the video or share the screenshot. The password has not been rotated.

## Phase 4 (file upload, tests)

- 2026-12-19 — AI: upload endpoint is `POST /api/documents/upload` (multipart form, field `file`). The new document is owned by the uploader and its title is the file name without the extension.
- 2026-12-19 — AI: the file type is decided by the file extension only (`.txt`, `.md`, case-insensitive). The content type sent by the browser is not trusted or checked. Wrong type gives 400.
- 2026-12-19 — AI: size limit is 1 MB (1,048,576 bytes). The server reads at most 1 MB + 1 byte and answers 413 if it got more. A file of exactly 1 MB is accepted.
- 2026-12-19 — AI: only UTF-8 text is accepted. A file that cannot be decoded (for example a binary file renamed to `.txt`) gives 400. An empty file is accepted and creates an empty document.
- 2026-12-19 — AI: `.txt` files: each line becomes a paragraph, with HTML special characters escaped, so text like `<b>` is shown literally. `.md` files: converted with the `markdown` package. Both then go through the same sanitizer as editor content.
- 2026-12-19 — AI: markdown heading levels 4-6 are mapped to level 3, because the editor only offers levels 1-3.
- 2026-12-19 — Known limitation: markdown features the editor does not support (links, code, block quotes, images, tables, horizontal rules) lose their formatting on import. Their text is kept as plain text; images are dropped.
- 2026-12-19 — Bug found by a test: with default settings the `markdown` package merged a bullet list followed directly by a numbered list into one bullet list. Fixed by enabling its `sane_lists` extension.
- 2026-12-19 — AI: the UI states the supported types and size next to the upload control, and the file picker is limited to `.txt,.md`. The browser does no other checking; errors come from the server and are shown in red.
- 2026-12-19 — AI: refactored `common.js`: the response handling was pulled out of `api()` into `readResponse()` so the new `apiUpload()` can share it.
- 2026-12-19 — Test result: 40 tests pass (16 access, 11 documents, 13 upload).
- 2026-12-19 — AI checked in headless Edge (throwaway page) that Quill loads the converted markdown correctly: headings, bold, italic, bullet list, nested bullets, numbered list all arrive as the right formats; a `.txt` upload keeps its lines and blank line.
- 2026-12-19 — Not tested: the upload form itself has not been used in a real browser by the AI.
- 2026-12-19 — Me: changed the AI's Phase 4 choice. The AI had accepted empty files (creating an empty document). I asked for empty files to be rejected with 400 and the message "The file is empty.", with a test. Done; "empty" means zero bytes (a file containing only spaces or blank lines is still accepted).

## Phase 5 (error handling, UI cleanup, documents)

- 2026-12-19 — AI: added one handler for malformed requests (missing or wrongly typed fields). FastAPI's default 422 answer is a list of technical objects, which the UI showed as "Something went wrong". The handler answers with one sentence in the same `{"detail": "..."}` shape as all other errors. Status stays 422.
- 2026-12-19 — AI: if the server cannot be reached at all, the UI now says "Cannot reach the server. Check your connection and try again." instead of the browser's "Failed to fetch".
- 2026-12-19 — AI: when an autosave fails, the status shows "Not saved" in red and the error says the next change will try again. There is no automatic retry timer.
- 2026-12-19 — Bug (AI's own, found while reading the code, not seen in use): after a failed autosave, a successful rename would have switched the status back to "Saved" although the text was not saved. Fixed by keeping the text's status separately from the rename.
- 2026-12-19 — AI: an address like `/documents/abc` now shows "Document not found" in the page instead of a raw JSON error.
- 2026-12-19 — AI: wrote `README.md`, `ARCHITECTURE.md` and `SUBMISSION.md`. The live URL is a placeholder because I did not give the AI the URL. `SUBMISSION.md` has `<CONFIRM>` markers where a manual browser check by me is claimed, and `<TO ADD>` markers for the AI workflow note and the video.
- 2026-12-19 — AI: `ARCHITECTURE.md` lists the known limitations, including last-save-wins as instructed before Phase 1.
- 2026-12-19 — Not done, listed as "with more time": HTTPS-only session cookie, size limit on content saved from the editor, version check to stop silent overwrites.
- 2026-12-19 — Test result: 41 tests pass (16 access, 11 documents, 14 upload).
- 2026-12-19 — AI loaded the real `/login` page in headless Edge and saw the three user buttons rendered by the page's JavaScript. The document list and editor pages need a login click, so the AI still has not exercised them in a browser.

## Phase 6 (deployment wrap-up)

- 2026-12-19 — Me: gave the live URL, https://collab-docs-t070.onrender.com/. The AI put it into `README.md` and `SUBMISSION.md`.
- 2026-12-19 — AI checked the whole git history (7 commits at the time, all branches, no stashes) for secrets. Method: listed every file path ever committed and searched every commit's content for database URLs with a password, Neon password prefixes, Neon host names, private keys and API key assignments. Result: nothing found. No `.env`, `.env.local`, `.neon`, database file, virtual environment or cache file was ever committed. The only secret-like string in the code is the development default for `SECRET_KEY` in `app/main.py`, which is not used in production.
- 2026-12-19 — AI checked the GitHub repository with an anonymous request to the GitHub API: it is public.
- 2026-12-19 — AI smoke-tested the live site with curl: login page and seeded users, 401 when not logged in, `.md` upload converted, empty file and `.pdf` rejected with the right messages, bob gets 403 before sharing, bob can edit after sharing but gets 403 on rename and share, script tag stripped. All as expected. The AI deleted its test document afterwards. A document titled "Persistence test", created by me, was left untouched.
- 2026-12-19 — AI created the source zip with `git archive` from the final commit, so it contains only tracked files (no `.venv`, SQLite file, caches, `.env.local` or `.neon`).
- 2026-12-19 — Still open, for me to do: confirm the `<CONFIRM>` rows in `SUBMISSION.md` by hand in a browser, add the AI workflow note and the video, push the final commit, upload the zip to Google Drive.
- 2026-12-19 — Me: I did the manual browser checks marked `<CONFIRM>` in `SUBMISSION.md` (autosave status, formatting after reload, upload, sharing) and told the AI they all passed. The AI removed the markers on my word; it did not see the checks. The source zip was rebuilt afterwards.
- 2026-12-19 — Me: recorded the walkthrough video and gave the AI the link. It was added to `SUBMISSION.md` and the source zip was rebuilt.
- 2026-12-19 — Me: I gave the AI the full assignment text for the first time. Until then it had only my own brief. It compared the deliverables with what existed and found two gaps: the assignment asks for one Google Drive folder (I had shared a single zip file), and for a text file with the video URL (there was none).
- 2026-12-19 — Added `VIDEO_URL.txt`. `SUBMISSION.md` now lists the Drive folder contents. `AI_WORKFLOW.md` was restructured to follow the four questions in the assignment (tools, where AI sped up the work, what was changed or rejected, how it was verified).
- 2026-12-19 — AI prepared a local folder, `C:\Users\mohmm\collab-docs-submission`, with the documents, the video URL file, the source and the source zip, for me to upload to Google Drive as one folder.
