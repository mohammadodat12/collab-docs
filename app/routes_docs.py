"""Document endpoints: list, create, upload, open, rename, save content, delete."""
from datetime import timezone

from fastapi import APIRouter, Depends, HTTPException, UploadFile
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.deps import get_current_user, get_db, get_document_for_user, require_owner
from app.models import Document, Share, User
from app.sanitize import clean_html
from app.upload import MAX_UPLOAD_BYTES, check_extension, file_to_html, title_from_filename

router = APIRouter(prefix="/api/documents")

MAX_TITLE_LENGTH = 200


class TitleBody(BaseModel):
    title: str


class ContentBody(BaseModel):
    content: str


def clean_title(title: str) -> str:
    """Trim the title and reject it if it is empty or too long."""
    title = title.strip()
    if not title:
        raise HTTPException(status_code=400, detail="Title cannot be empty")
    if len(title) > MAX_TITLE_LENGTH:
        raise HTTPException(status_code=400, detail=f"Title cannot be longer than {MAX_TITLE_LENGTH} characters")
    return title


def document_to_dict(doc: Document, user: User, include_content: bool = False) -> dict:
    """Turn a Document row into the JSON we send to the browser."""
    updated_at = doc.updated_at
    if updated_at.tzinfo is None:
        # SQLite drops the timezone. We always store UTC, so we put it back.
        updated_at = updated_at.replace(tzinfo=timezone.utc)
    data = {
        "id": doc.id,
        "title": doc.title,
        "owner": doc.owner.username,
        "is_owner": doc.owner_id == user.id,
        "updated_at": updated_at.isoformat(),
    }
    if include_content:
        data["content"] = doc.content
    return data


@router.get("")
def list_documents(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    owned = (
        db.query(Document)
        .filter(Document.owner_id == user.id)
        .order_by(Document.updated_at.desc())
        .all()
    )
    # Documents that have a share row for me.
    shared = (
        db.query(Document)
        .join(Share, Share.document_id == Document.id)
        .filter(Share.user_id == user.id)
        .order_by(Document.updated_at.desc())
        .all()
    )
    return {
        "owned": [document_to_dict(d, user) for d in owned],
        "shared": [document_to_dict(d, user) for d in shared],
    }


@router.post("", status_code=201)
def create_document(body: TitleBody, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    doc = Document(title=clean_title(body.title), content="", owner_id=user.id)
    db.add(doc)
    db.commit()
    return document_to_dict(doc, user, include_content=True)


@router.post("/upload", status_code=201)
def upload_document(file: UploadFile, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    """A .txt or .md file (max 1 MB) becomes a new document owned by the uploader."""
    filename = file.filename or ""
    extension = check_extension(filename)

    # Read one byte more than the limit: if we get it, the file is too big.
    data = file.file.read(MAX_UPLOAD_BYTES + 1)
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="File is too large. The maximum size is 1 MB.")
    if len(data) == 0:
        raise HTTPException(status_code=400, detail="The file is empty.")

    doc = Document(
        title=title_from_filename(filename),
        content=file_to_html(extension, data),
        owner_id=user.id,
    )
    db.add(doc)
    db.commit()
    return document_to_dict(doc, user, include_content=True)


@router.get("/{doc_id}")
def get_document(doc_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    doc = get_document_for_user(doc_id, db, user)
    return document_to_dict(doc, user, include_content=True)


@router.patch("/{doc_id}")
def rename_document(doc_id: int, body: TitleBody, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    doc = get_document_for_user(doc_id, db, user)
    require_owner(doc, user)
    doc.title = clean_title(body.title)
    db.commit()
    return document_to_dict(doc, user)


@router.put("/{doc_id}/content")
def save_content(doc_id: int, body: ContentBody, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    doc = get_document_for_user(doc_id, db, user)
    # Sanitize on every save. If two people save, the last save wins.
    doc.content = clean_html(body.content)
    db.commit()
    return document_to_dict(doc, user)


@router.delete("/{doc_id}")
def delete_document(doc_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    doc = get_document_for_user(doc_id, db, user)
    require_owner(doc, user)
    db.delete(doc)
    db.commit()
    return {"ok": True}
