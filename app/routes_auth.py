"""Login, logout, and "who am I". No passwords: you pick one of the seeded users."""
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.deps import get_current_user, get_db
from app.models import User

router = APIRouter(prefix="/api")


class LoginRequest(BaseModel):
    username: str


@router.get("/users")
def list_users(db: Session = Depends(get_db)):
    """Used by the login screen to show the users you can pick."""
    users = db.query(User).order_by(User.username).all()
    return [{"id": u.id, "username": u.username} for u in users]


@router.post("/login")
def login(body: LoginRequest, request: Request, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == body.username.strip().lower()).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    # The session is stored in a signed cookie (see SessionMiddleware in main.py).
    request.session["user_id"] = user.id
    return {"id": user.id, "username": user.username}


@router.post("/logout")
def logout(request: Request):
    request.session.clear()
    return {"ok": True}


@router.get("/me")
def me(user: User = Depends(get_current_user)):
    return {"id": user.id, "username": user.username}
