# AI workflow note

## Tool

I built this project with Claude Code, Anthropic's coding assistant, running in my
terminal. It wrote most of the code, tests and documents. I set the scope, made the
design decisions, did the deployment steps and the browser testing, and decided
what to keep.

## How I set it up

Before any code was written I gave it a written brief with:

- A fixed stack: FastAPI, SQLAlchemy, SQLite locally and Postgres in production,
  plain HTML/CSS/JavaScript with Quill from a CDN, pytest. I know Python and SQL
  well and I am weaker at frontend, so I ruled out React and any build step. I
  wanted code I could explain line by line.
- The required features, and a list of things it must not build.
- Six phases. After each phase it had to stop, tell me how to run and test the
  work by hand, and explain the code in plain English. It only went on when I
  said "continue".
- A rule that it shows me the file structure and data model first and waits for
  my approval.
- A rule that it keeps `DECISIONS.md`, a dated log of every design choice, bug
  and change I asked for. This note is written from that log.

## Decisions I made

- Approved the three-table data model (`users`, `documents`, `shares`).
- Markdown uploads are converted to formatted text and then sanitized like any
  other content.
- Added owner-only delete with a confirmation prompt. The assistant had noticed
  my brief mentioned delete in the sharing rules but not in the feature list, and
  asked.
- Moved the project out of my OneDrive Desktop folder, after it warned that
  OneDrive sync can lock the SQLite file.
- Git from the first phase, one commit per phase, and no secrets in the repo.
- Two people editing the same document: last save wins. I chose not to build
  conflict handling in the time available, and had it listed as a known limitation.
- Did a trial deployment before Phase 4 rather than at the end, so that hosting
  problems would show up while there was still time. I chose Render and Neon and
  pinned Python 3.10 to match my machine.
- Overruled one of its choices: it accepted empty uploaded files and created an
  empty document. I had it reject them with a 400 and add a test.

## Where the output was wrong or limited

- **Markdown lists.** A bullet list followed by a numbered list was merged into
  one bullet list by the markdown library's default settings. One of the upload
  tests failed on it, and the fix was a library option (`sane_lists`).
- **pytest.** Version 9.2.0 crashed on startup with my Python 3.10.0, even in an
  empty folder. It was pinned to 8.4.2. The cause was not investigated.
- **Repeated spaces.** Two spaces in a row become one after a reload, because of
  how Quill reads HTML back. This was found by a round-trip test and is
  documented, not fixed.
- **Save status.** After a failed autosave, a successful rename would have shown
  "Saved" although the text was not saved. This was found by reading the code,
  not in use, and fixed.
- **File structure.** It split the single JavaScript file I had approved into one
  file per page without asking first. It told me afterwards and I kept the change,
  because the smaller files are easier to explain.
- **Browser testing.** The assistant could not click through the pages. It tested
  the API with curl and pytest, and tested the editor's formatting round trip in a
  headless browser, but the document list, editor and sharing screens were never
  opened by it. I tested those myself.

## How I checked the work

- 41 pytest tests: access control (16), documents (11), upload (14). I asked for
  specific cases in the brief: no access gives 403, a shared user can open and
  edit, a shared user cannot share.
- Manual checks in the browser on the live site: autosave status, formatting
  after a reload, file upload, and sharing between two users in separate windows.
- The app was run against the production Postgres database before I relied on it.
- The full git history was scanned for secrets, `.env` files and database files.
  Nothing was found.
- An end-to-end check of the live site after the final deployment.

## What I took from it

- A written brief with fixed scope, phases and stop points kept the work
  reviewable. Without the stops I would have received a large amount of code at
  once and could not have explained it.
- Tests found problems that reading the code did not, such as the merged
  markdown lists.
- The assistant's statements about frontend behaviour needed a real browser
  before I trusted them. It said so itself each time, which made it clear what
  was left for me to check.
- Keeping the decision log during the work, not afterwards, is what made this
  note possible to write accurately.
