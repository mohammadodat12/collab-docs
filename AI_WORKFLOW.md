# AI workflow note

## Which AI tools I used

One tool: Claude Code, Anthropic's coding assistant, running in my terminal. It
wrote most of the code, tests and document drafts. I set the scope, made the
design decisions, did the deployment steps and the browser testing, and decided
what to keep.

## How I worked with it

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

## Where AI materially sped up my work

- **Frontend.** This is my weakest area. The three pages, the Quill setup, the
  autosave logic and the share panel were written by the assistant, with comments
  I could follow.
- **Tests.** It wrote the 41 pytest tests, including the test setup that gives
  each simulated user a separate cookie jar.
- **Library details.** It knew that Quill 2 marks list items with a `data-list`
  attribute, so the sanitizer had to allow it, and it proposed `nh3` because
  `bleach` is deprecated.
- **Deployment.** It checked the current free tier limits of Render and Neon,
  found how to pin the Python version on Render, and added a database setting
  (`pool_pre_ping`) for Neon's idle suspend before the first deploy.
- **Documents.** First drafts of the README, architecture note and submission list.

## What AI output I changed or rejected

- **Empty uploads.** It accepted empty files and created an empty document. I
  had it reject them with a 400 and add a test.
- **Project location.** It first created the project on my Desktop, which is
  inside OneDrive. After it warned that OneDrive sync can lock the SQLite file, I
  had it move the project.
- **Conflict handling.** I told it not to build any. Two people editing the same
  document means the last save wins, and that is listed as a known limitation.
- **Delete.** My brief mentioned delete in the sharing rules but not in the
  feature list. It asked instead of guessing, and I added owner-only delete.
- **File structure.** It split the single JavaScript file I had approved into
  one file per page without asking first. It told me afterwards. I kept the
  change, because the smaller files are easier to explain.

Output that was wrong and had to be fixed:

- **Markdown lists.** A bullet list followed by a numbered list was merged into
  one bullet list by the markdown library's default settings. An upload test
  failed on it, and the fix was a library option (`sane_lists`).
- **Save status.** After a failed autosave, a successful rename would have shown
  "Saved" although the text was not saved. This was found by reading the code and fixed.
- **pytest.** Version 9.2.0 crashed on startup with my Python 3.10.0, even in an
  empty folder. It was pinned to 8.4.2. The cause was not investigated.
- **Repeated spaces.** Two spaces in a row become one after a reload, because of
  how Quill reads HTML back. This was found by a round-trip test and is
  documented, not fixed.

## How I verified correctness, UX quality and reliability

- **Correctness:** 41 automated tests: access control (16), documents (11),
  upload (14). I asked for specific cases in the brief: no access gives 403, a
  shared user can open and edit, a shared user cannot share.
- **UX quality:** the assistant could not click through the pages. It tested the
  API with curl and pytest, and the editor's formatting round trip in a headless
  browser, but the document list, editor and sharing screens were never opened
  by it. I tested those myself in the browser on the live site: autosave status,
  formatting after a reload, file upload, and sharing between two users in
  separate windows.
- **Reliability:** I did a trial deployment before the last two phases, so
  hosting problems would show up early. The app was run against the production
  Postgres database before I relied on it, and the live site was checked end to
  end after the final deployment.
- **Safety of the repository:** the full git history was scanned for secrets,
  `.env` files and database files. Nothing was found.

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
