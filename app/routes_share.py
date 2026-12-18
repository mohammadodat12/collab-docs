"""Sharing endpoints. Only the owner of a document can use them."""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.deps import get_current_user, get_db, get_document_for_user, require_owner
from app.models import Share, User

router = APIRouter(prefix="/api/documents/{doc_id}/shares")


class ShareBody(BaseModel):
    username: str


@router.get("")
def list_shares(doc_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    """Who has this document been shared with?"""
    doc = get_document_for_user(doc_id, db, user)
    require_owner(doc, user)
    return [{"user_id": s.user_id, "username": s.user.username} for s in doc.shares]


@router.post("", status_code=201)
def share_document(doc_id: int, body: ShareBody, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    doc = get_document_for_user(doc_id, db, user)
    require_owner(doc, user)

    username = body.username.strip().lower()
    if not username:
        raise HTTPException(status_code=400, detail="Enter a username to share with")

    target = db.query(User).filter(User.username == username).first()
    if target is None:
        raise HTTPException(status_code=404, detail=f'There is no user called "{username}"')
    if target.id == user.id:
        raise HTTPException(status_code=400, detail="You cannot share a document with yourself")
    if any(s.user_id == target.id for s in doc.shares):
        raise HTTPException(status_code=400, detail=f"Already shared with {target.username}")

    db.add(Share(document_id=doc.id, user_id=target.id))
    db.commit()
    return {"user_id": target.id, "username": target.username}


@router.delete("/{user_id}")
def unshare_document(doc_id: int, user_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    doc = get_document_for_user(doc_id, db, user)
    require_owner(doc, user)

    share = db.query(Share).filter(Share.document_id == doc.id, Share.user_id == user_id).first()
    if share is None:
        raise HTTPException(status_code=404, detail="This document is not shared with that user")
    db.delete(share)
    db.commit()
    return {"ok": True}
