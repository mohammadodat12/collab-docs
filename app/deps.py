"""Shared dependencies that the route functions ask for."""
from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import User


def get_db():
    """Open a database session for one request, and always close it."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    """Return the logged-in user, or answer 401 if nobody is logged in."""
    user_id = request.session.get("user_id")
    user = db.get(User, user_id) if user_id is not None else None
    if user is None:
        request.session.clear()
        raise HTTPException(status_code=401, detail="Not logged in")
    return user
