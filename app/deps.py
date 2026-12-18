"""Shared dependencies that the route functions ask for."""
from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import Document, User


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


def can_access(doc: Document, user: User) -> bool:
    """Can this user open and edit this document? Yes if they own it or it is shared with them."""
    if doc.owner_id == user.id:
        return True
    return any(share.user_id == user.id for share in doc.shares)


def get_document_for_user(doc_id: int, db: Session, user: User) -> Document:
    """Load a document. 404 if it does not exist, 403 if the user has no access."""
    doc = db.get(Document, doc_id)
    if doc is None:
        raise HTTPException(status_code=404, detail="Document not found")
    if not can_access(doc, user):
        raise HTTPException(status_code=403, detail="You do not have access to this document")
    return doc


def require_owner(doc: Document, user: User) -> None:
    """403 unless the user owns the document. Used for rename, delete and sharing."""
    if doc.owner_id != user.id:
        raise HTTPException(status_code=403, detail="Only the owner can do this")
