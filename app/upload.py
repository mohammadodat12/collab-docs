"""Turns an uploaded .txt or .md file into a title and safe HTML for a new document."""
import html
import os
import re

import markdown
from fastapi import HTTPException

from app.sanitize import clean_html

ALLOWED_EXTENSIONS = {".txt", ".md"}
MAX_UPLOAD_BYTES = 1024 * 1024  # 1 MB
MAX_TITLE_LENGTH = 200


def check_extension(filename: str) -> str:
    """Return the file extension (".txt" or ".md"), or answer 400 for anything else."""
    extension = os.path.splitext(filename)[1].lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type. Only .txt and .md files can be uploaded.",
        )
    return extension


def title_from_filename(filename: str) -> str:
    """ "Meeting notes.md" -> "Meeting notes" """
    name = os.path.basename(filename.replace("\\", "/"))
    title = os.path.splitext(name)[0].strip()[:MAX_TITLE_LENGTH]
    return title or "Untitled"


def decode_text(data: bytes) -> str:
    """Bytes -> text. We only accept UTF-8, which is what text editors save by default."""
    try:
        # "utf-8-sig" also removes the invisible marker Windows Notepad may add at the start.
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise HTTPException(
            status_code=400,
            detail="This file is not valid UTF-8 text, so it cannot be imported.",
        )


def text_to_html(text: str) -> str:
    """Plain text: every line becomes a paragraph. Special characters are escaped."""
    paragraphs = []
    for line in text.splitlines():
        if line.strip():
            paragraphs.append("<p>" + html.escape(line) + "</p>")
        else:
            paragraphs.append("<p><br></p>")  # keep empty lines
    return "".join(paragraphs)


def markdown_to_html(text: str) -> str:
    """Markdown: convert to HTML with the markdown package."""
    # "sane_lists" keeps a bullet list and a numbered list apart when one follows the other.
    converted = markdown.markdown(text, extensions=["sane_lists"])
    # The editor only has heading levels 1-3, so smaller headings become level 3.
    return re.sub(r"<(/?)h[456]>", r"<\1h3>", converted)


def file_to_html(extension: str, data: bytes) -> str:
    text = decode_text(data)
    if extension == ".md":
        content = markdown_to_html(text)
    else:
        content = text_to_html(text)
    # Uploaded content goes through the same sanitizer as content typed in the editor.
    return clean_html(content)
