# Architecture

## Overview

One FastAPI service does everything: it serves three static pages (login, document
list, editor) and a JSON API under `/api`. The pages are plain HTML, CSS and
JavaScript with no build step; the editor is Quill, loaded from a CDN. Data is in
one SQL database through SQLAlchemy: SQLite locally, Postgres (Neon) in production,
selected by the `DATABASE_URL` environment variable.

```
Browser (HTML + JS + Quill)  --fetch, JSON-->  FastAPI  --SQLAlchemy-->  SQLite / Postgres
```

## Data model

| Table       | Columns                                                        |
|-------------|----------------------------------------------------------------|
| `users`     | `id`, `username` (unique)                                      |
| `documents` | `id`, `title`, `content` (sanitized HTML), `owner_id`, `created_at`, `updated_at` |
| `shares`    | `id`, `document_id`, `user_id`, unique (`document_id`, `user_id`) |

A document has exactly one owner. A row in `shares` means that user can view and edit it.

## How the important parts work

- **Login:** the user picks a name; the server stores the user id in a signed cookie
  (Starlette `SessionMiddleware`). The signature stops a user from changing the id.
- **Access control:** one function, `can_access` in `app/deps.py`, decides who may open
  a document (owner or shared user). Every document and sharing endpoint first calls
  `get_document_for_user` (404 if missing, 403 if no access). Rename, delete and
  sharing also call `require_owner`. The UI hides buttons a user cannot use, but that
  is only for convenience; the server is what enforces the rules.
- **Saving:** the editor waits one second after the last keystroke and sends the whole
  document as HTML. The server sanitizes it and overwrites the stored content.
- **Sanitizing:** `app/sanitize.py` keeps an allowlist of the tags the toolbar can
  produce and strips everything else (scripts, event handlers, links, images, styles).
  It runs on every save and on every upload.
- **Upload:** `.txt` lines become escaped paragraphs; `.md` is converted with the
  `markdown` package. The result goes through the same sanitizer.

## What was prioritized

1. Server-side access control, with tests for every rule.
2. Formatting that survives save and reload, and content that is always sanitized.
3. Code that is small and readable: one file per concern, no frameworks on the frontend.
4. A real deployment on free hosting with a database that keeps its data.

## What was cut, and why

| Cut                                   | Why                                                        |
|---------------------------------------|------------------------------------------------------------|
| Real-time collaboration               | Out of scope. It needs WebSockets and merge logic.         |
| Conflict handling between two editors | Out of scope by decision. See limitations.                 |
| Real authentication, signup, passwords| Out of scope. Login is a user picker for the demo.         |
| Comments, version history, PDF export | Out of scope.                                              |
| Roles beyond owner / editor           | Out of scope. There is no read-only sharing.               |
| Database migrations (Alembic)         | Tables are created at startup; the schema never changed.   |
| Automated browser tests               | Time. The API is tested with pytest; the UI is checked by hand. |

## Known limitations

- **Last save wins.** If two users edit the same document at the same time, each save
  overwrites the whole document, so the slower typist can lose text. Nothing warns
  them, and an open editor does not show the other user's changes until it is reloaded.
- **Repeated spaces collapse.** Two or more spaces in a row become one after a reload,
  because Quill collapses whitespace when it reads HTML back.
- **Markdown import is partial.** Links, code, block quotes and tables lose their
  formatting (the text is kept) and images are dropped. Heading levels 4-6 become level 3.
- **Upload type is judged by file extension**, plus a check that the content is UTF-8 text.
- **403 reveals that a document exists.** A user without access gets 403 rather than 404.
- **No size limit on document content** saved from the editor (uploads are limited to 1 MB).
- **The session cookie is signed, not encrypted,** and is not marked HTTPS-only.
- **Free hosting sleeps.** The first request after a quiet period takes about a minute.

## With 2-4 more hours

1. Stop silent overwrites: store a version number on each document, send it with every
   save, and reject a save made from an old version with a clear "someone else changed
   this document" message.
2. Refresh an open document periodically, so a second user's changes appear without a reload.
3. Browser tests (Playwright) for the editor: type, format, reload, share.
4. Harden the session cookie (HTTPS-only in production) and add a size limit for saved content.
5. Keep repeated spaces, and keep links and code when importing Markdown.
6. Alembic migrations, so the schema can change without recreating tables.
