"""Tests for access control and sharing.

alice is always the owner. bob is the user she shares with. carol has no access.
"""
from tests.conftest import create_document


def share(owner, doc_id, username):
    return owner.post(f"/api/documents/{doc_id}/shares", json={"username": username})


# ---------- not logged in ----------

def test_not_logged_in_gets_401(login, anonymous):
    doc_id = create_document(login("alice"))
    assert anonymous.get("/api/documents").status_code == 401
    assert anonymous.post("/api/documents", json={"title": "x"}).status_code == 401
    assert anonymous.get(f"/api/documents/{doc_id}").status_code == 401
    assert anonymous.put(f"/api/documents/{doc_id}/content", json={"content": "x"}).status_code == 401
    assert anonymous.get(f"/api/documents/{doc_id}/shares").status_code == 401


# ---------- no access = 403 ----------

def test_user_with_no_access_gets_403_everywhere(login):
    alice, carol = login("alice"), login("carol")
    doc_id = create_document(alice)
    alice.put(f"/api/documents/{doc_id}/content", json={"content": "<p>private</p>"})

    assert carol.get(f"/api/documents/{doc_id}").status_code == 403
    assert carol.put(f"/api/documents/{doc_id}/content", json={"content": "<p>hacked</p>"}).status_code == 403
    assert carol.patch(f"/api/documents/{doc_id}", json={"title": "hacked"}).status_code == 403
    assert carol.delete(f"/api/documents/{doc_id}").status_code == 403
    assert carol.get(f"/api/documents/{doc_id}/shares").status_code == 403
    assert share(carol, doc_id, "carol").status_code == 403
    assert carol.delete(f"/api/documents/{doc_id}/shares/1").status_code == 403

    # Nothing changed.
    doc = alice.get(f"/api/documents/{doc_id}").json()
    assert doc["title"] == "My doc"
    assert doc["content"] == "<p>private</p>"


def test_user_with_no_access_does_not_see_document_in_lists(login):
    alice, carol = login("alice"), login("carol")
    create_document(alice)
    assert carol.get("/api/documents").json() == {"owned": [], "shared": []}


# ---------- shared user ----------

def test_shared_user_can_open_and_edit(login):
    alice, bob = login("alice"), login("bob")
    doc_id = create_document(alice)
    assert share(alice, doc_id, "bob").status_code == 201

    opened = bob.get(f"/api/documents/{doc_id}")
    assert opened.status_code == 200
    assert opened.json()["is_owner"] is False
    assert opened.json()["owner"] == "alice"

    saved = bob.put(f"/api/documents/{doc_id}/content", json={"content": "<p>from bob</p>"})
    assert saved.status_code == 200
    assert alice.get(f"/api/documents/{doc_id}").json()["content"] == "<p>from bob</p>"


def test_shared_document_is_listed_under_shared_with_me(login):
    alice, bob = login("alice"), login("bob")
    doc_id = create_document(alice)
    share(alice, doc_id, "bob")

    bobs = bob.get("/api/documents").json()
    assert bobs["owned"] == []
    assert [d["id"] for d in bobs["shared"]] == [doc_id]

    alices = alice.get("/api/documents").json()
    assert [d["id"] for d in alices["owned"]] == [doc_id]
    assert alices["shared"] == []


def test_shared_user_cannot_share(login):
    alice, bob = login("alice"), login("bob")
    doc_id = create_document(alice)
    share(alice, doc_id, "bob")

    assert share(bob, doc_id, "carol").status_code == 403
    assert bob.get(f"/api/documents/{doc_id}/shares").status_code == 403
    assert login("carol").get(f"/api/documents/{doc_id}").status_code == 403


def test_shared_user_cannot_rename_or_delete(login):
    alice, bob = login("alice"), login("bob")
    doc_id = create_document(alice, "Original")
    share(alice, doc_id, "bob")

    assert bob.patch(f"/api/documents/{doc_id}", json={"title": "Bob's now"}).status_code == 403
    assert bob.delete(f"/api/documents/{doc_id}").status_code == 403
    assert alice.get(f"/api/documents/{doc_id}").json()["title"] == "Original"


def test_shared_user_cannot_remove_access(login):
    alice, bob = login("alice"), login("bob")
    doc_id = create_document(alice)
    bob_id = share(alice, doc_id, "bob").json()["user_id"]
    assert bob.delete(f"/api/documents/{doc_id}/shares/{bob_id}").status_code == 403


# ---------- owner manages sharing ----------

def test_owner_can_list_and_remove_access(login):
    alice, bob = login("alice"), login("bob")
    doc_id = create_document(alice)
    bob_id = share(alice, doc_id, "bob").json()["user_id"]

    shares = alice.get(f"/api/documents/{doc_id}/shares").json()
    assert shares == [{"user_id": bob_id, "username": "bob"}]

    assert alice.delete(f"/api/documents/{doc_id}/shares/{bob_id}").status_code == 200
    assert alice.get(f"/api/documents/{doc_id}/shares").json() == []
    # bob is locked out again.
    assert bob.get(f"/api/documents/{doc_id}").status_code == 403
    assert bob.get("/api/documents").json()["shared"] == []


def test_share_with_unknown_user_is_404(login):
    alice = login("alice")
    doc_id = create_document(alice)
    response = share(alice, doc_id, "dave")
    assert response.status_code == 404
    assert "dave" in response.json()["detail"]


def test_share_with_yourself_is_rejected(login):
    alice = login("alice")
    doc_id = create_document(alice)
    response = share(alice, doc_id, "alice")
    assert response.status_code == 400
    assert response.json()["detail"] == "You cannot share a document with yourself"


def test_share_twice_is_rejected(login):
    alice = login("alice")
    doc_id = create_document(alice)
    assert share(alice, doc_id, "bob").status_code == 201
    assert share(alice, doc_id, "bob").status_code == 400
    assert len(alice.get(f"/api/documents/{doc_id}/shares").json()) == 1


def test_share_with_empty_username_is_rejected(login):
    alice = login("alice")
    doc_id = create_document(alice)
    assert share(alice, doc_id, "   ").status_code == 400


def test_remove_access_that_does_not_exist_is_404(login):
    alice = login("alice")
    doc_id = create_document(alice)
    assert alice.delete(f"/api/documents/{doc_id}/shares/2").status_code == 404


def test_share_missing_document_is_404(login):
    alice = login("alice")
    assert share(alice, 9999, "bob").status_code == 404


def test_deleting_document_removes_its_shares(login):
    alice, bob = login("alice"), login("bob")
    doc_id = create_document(alice)
    share(alice, doc_id, "bob")
    assert alice.delete(f"/api/documents/{doc_id}").status_code == 200
    assert bob.get("/api/documents").json()["shared"] == []
    assert bob.get(f"/api/documents/{doc_id}").status_code == 404
