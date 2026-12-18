"""Entry point. Run with:  uvicorn app.main:app --reload"""
import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from app import routes_auth, routes_docs, routes_share
from app.database import Base, SessionLocal, engine
from app.seed import seed_users

STATIC_DIR = Path(__file__).parent / "static"

# Used to sign the session cookie. The default is for local development only;
# production must set the SECRET_KEY environment variable.
SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-secret-not-for-production")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Runs once at startup: create tables and the seeded users."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_users(db)
    finally:
        db.close()
    yield


app = FastAPI(title="Collab Docs", lifespan=lifespan)
app.add_middleware(SessionMiddleware, secret_key=SECRET_KEY, same_site="lax")
app.include_router(routes_auth.router)
app.include_router(routes_docs.router)
app.include_router(routes_share.router)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.exception_handler(RequestValidationError)
async def malformed_request(request: Request, exc: RequestValidationError):
    """A request with a missing or wrongly typed field (for example an upload with no file).

    FastAPI's default answer is a list of technical details. We answer with one
    readable sentence instead, in the same {"detail": "..."} shape as every other error.
    """
    first = exc.errors()[0]
    field = first["loc"][-1]
    return JSONResponse(status_code=422, content={"detail": f"Invalid request ({field}): {first['msg']}"})


@app.get("/login")
def login_page():
    return FileResponse(STATIC_DIR / "login.html")


@app.get("/")
def index_page(request: Request):
    if "user_id" not in request.session:
        return RedirectResponse("/login")
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/documents/{doc_id}")
def editor_page(doc_id: str, request: Request):
    # This only serves the page. The page then asks the API for the document,
    # and the API is where access is checked.
    if "user_id" not in request.session:
        return RedirectResponse("/login")
    return FileResponse(STATIC_DIR / "editor.html")
