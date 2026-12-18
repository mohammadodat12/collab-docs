"""Cleans HTML before it is stored, so a document can never run scripts.

We use an allowlist: only the tags the editor toolbar can produce are kept.
Everything else (<script>, <img onerror=...>, <a href="javascript:...">,
style attributes, event handlers) is removed by the nh3 library.
"""
import nh3

ALLOWED_TAGS = {"p", "br", "strong", "b", "em", "i", "u", "h1", "h2", "h3", "ol", "ul", "li"}

# Quill marks each list item with data-list="bullet" or data-list="ordered".
ALLOWED_ATTRIBUTES = {"li": {"data-list"}}

# Quill marks nested list items with a class like "ql-indent-1".
ALLOWED_CLASSES = {"li": {f"ql-indent-{n}" for n in range(1, 9)}}


def clean_html(html: str) -> str:
    return nh3.clean(
        html,
        tags=ALLOWED_TAGS,
        attributes=ALLOWED_ATTRIBUTES,
        allowed_classes=ALLOWED_CLASSES,
    )
