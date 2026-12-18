"""Tests for creating, renaming, saving and deleting documents."""
from tests.conftest import create_document


def test_create_document(login):
    alice = login("alice")
    response = alice.post("/api/documents", json={"title": "Meeting notes"})
    assert response.status_code == 201
    doc = response.json()
    assert doc["title"] == "Meeting notes"
    assert doc["owner"] == "alice"
    assert doc["is_owner"] is True
    assert doc["content"] == ""


def test_create_trims_title(login):
    alice = login("alice")
    response = alice.post("/api/documents", json={"title": "   Padded   "})
    assert response.json()["title"] == "Padded"


def test_create_with_empty_title_is_rejected(login):
    alice = login("alice")
    for bad_title in ["", "    "]:
        response = alice.post("/api/documents", json={"title": bad_title})
        assert response.status_code == 400
        assert response.json()["detail"] == "Title cannot be empty"


def test_create_with_too_long_title_is_rejected(login):
    alice = login("alice")
    response = alice.post("/api/documents", json={"title": "x" * 201})
    assert response.status_code == 400


def test_new_document_appears_in_my_documents(login):
    alice = login("alice")
    doc_id = create_document(alice, "Listed")
    data = alice.get("/api/documents").json()
    assert [d["id"] for d in data["owned"]] == [doc_id]
    assert data["shared"] == []


def test_rename_document(login):
    alice = login("alice")
    doc_id = create_document(alice, "Old name")
    response = alice.patch(f"/api/documents/{doc_id}", json={"title": "New name"})
    assert response.status_code == 200
    assert alice.get(f"/api/documents/{doc_id}").json()["title"] == "New name"


def test_rename_to_empty_title_is_rejected(login):
    alice = login("alice")
    doc_id = create_document(alice, "Keep me")
    response = alice.patch(f"/api/documents/{doc_id}", json={"title": "  "})
    assert response.status_code == 400
    assert alice.get(f"/api/documents/{doc_id}").json()["title"] == "Keep me"


def test_save_and_reopen_keeps_formatting(login):
    alice = login("alice")
    doc_id = create_document(alice)
    html = (
        "<h1>Title</h1>"
        "<p><strong>bold</strong> <em>italic</em> <u>underline</u></p>"
        '<ol><li data-list="bullet">a bullet</li><li data-list="ordered">a number</li></ol>'
    )
    response = alice.put(f"/api/documents/{doc_id}/content", json={"content": html})
    assert response.status_code == 200
    assert alice.get(f"/api/documents/{doc_id}").json()["content"] == html


def test_save_removes_scripts(login):
    alice = login("alice")
    doc_id = create_document(alice)
    dangerous = (
        "<p>hello</p>"
        "<script>alert(1)</script>"
        '<img src="x" onerror="alert(1)">'
        '<p onclick="alert(1)">click</p>'
        '<a href="javascript:alert(1)">link</a>'
    )
    alice.put(f"/api/documents/{doc_id}/content", json={"content": dangerous})
    stored = alice.get(f"/api/documents/{doc_id}").json()["content"]
    assert "<p>hello</p>" in stored
    for forbidden in ["<script", "alert", "onerror", "onclick", "javascript:", "<img", "<a"]:
        assert forbidden not in stored


def test_missing_document_is_404(login):
    alice = login("alice")
    assert alice.get("/api/documents/9999").status_code == 404
    assert alice.patch("/api/documents/9999", json={"title": "x"}).status_code == 404
    assert alice.put("/api/documents/9999/content", json={"content": "x"}).status_code == 404
    assert alice.delete("/api/documents/9999").status_code == 404


def test_owner_can_delete(login):
    alice = login("alice")
    doc_id = create_document(alice)
    assert alice.delete(f"/api/documents/{doc_id}").status_code == 200
    assert alice.get(f"/api/documents/{doc_id}").status_code == 404
    assert alice.get("/api/documents").json()["owned"] == []
