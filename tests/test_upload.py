"""Tests for uploading .txt and .md files."""

ONE_MB = 1024 * 1024


def upload(client, filename, data: bytes):
    return client.post("/api/documents/upload", files={"file": (filename, data)})


# ---------- accepted files ----------

def test_upload_txt_becomes_a_document(login):
    alice = login("alice")
    response = upload(alice, "shopping list.txt", b"milk\neggs\n\nbread")
    assert response.status_code == 201
    doc = response.json()
    assert doc["title"] == "shopping list"
    assert doc["owner"] == "alice"
    assert doc["content"] == "<p>milk</p><p>eggs</p><p><br></p><p>bread</p>"


def test_uploaded_document_is_editable_and_listed(login):
    alice = login("alice")
    doc_id = upload(alice, "notes.txt", b"hello").json()["id"]

    assert [d["id"] for d in alice.get("/api/documents").json()["owned"]] == [doc_id]
    saved = alice.put(f"/api/documents/{doc_id}/content", json={"content": "<p>edited</p>"})
    assert saved.status_code == 200
    assert alice.get(f"/api/documents/{doc_id}").json()["content"] == "<p>edited</p>"


def test_upload_md_is_converted_to_formatted_text(login):
    alice = login("alice")
    markdown_text = b"# Big title\n\nSome **bold** and *italic* text.\n\n- one\n- two\n\n1. first\n2. second\n"
    response = upload(alice, "readme.md", markdown_text)
    assert response.status_code == 201
    content = response.json()["content"]
    assert "<h1>Big title</h1>" in content
    assert "<strong>bold</strong>" in content
    assert "<em>italic</em>" in content
    assert "<ul>" in content and "<li>one</li>" in content
    assert "<ol>" in content and "<li>first</li>" in content


def test_upload_extension_check_ignores_upper_case(login):
    alice = login("alice")
    assert upload(alice, "NOTES.TXT", b"hi").status_code == 201
    assert upload(alice, "README.MD", b"# hi").status_code == 201


def test_upload_txt_does_not_treat_text_as_html(login):
    alice = login("alice")
    content = upload(alice, "code.txt", b"<b>not bold</b> & <script>alert(1)</script>").json()["content"]
    assert "<b>" not in content
    assert "<script" not in content
    assert "&lt;b&gt;not bold&lt;/b&gt;" in content  # shown as plain text


def test_upload_md_is_sanitized(login):
    alice = login("alice")
    markdown_text = b'# Title\n\n<script>alert(1)</script>\n\n<img src="x" onerror="alert(1)">\n\n[click](javascript:alert(1))\n'
    content = upload(alice, "evil.md", markdown_text).json()["content"]
    assert "<h1>Title</h1>" in content
    for forbidden in ["<script", "onerror", "javascript:", "<img", "<a"]:
        assert forbidden not in content


def test_upload_exactly_1mb_is_accepted(login):
    alice = login("alice")
    assert upload(alice, "big.txt", b"a" * ONE_MB).status_code == 201


def test_uploaded_document_is_private_to_the_uploader(login):
    alice, bob = login("alice"), login("bob")
    doc_id = upload(alice, "private.txt", b"secret").json()["id"]
    assert bob.get(f"/api/documents/{doc_id}").status_code == 403


# ---------- rejected files ----------

def test_upload_other_file_types_are_rejected(login):
    alice = login("alice")
    for filename in ["report.pdf", "page.html", "photo.png", "script.py", "notes.txt.exe", "noextension"]:
        response = upload(alice, filename, b"some content")
        assert response.status_code == 400, filename
        assert ".txt and .md" in response.json()["detail"]
    # Nothing was created.
    assert alice.get("/api/documents").json()["owned"] == []


def test_upload_larger_than_1mb_is_rejected(login):
    alice = login("alice")
    response = upload(alice, "huge.txt", b"a" * (ONE_MB + 1))
    assert response.status_code == 413
    assert "1 MB" in response.json()["detail"]
    assert alice.get("/api/documents").json()["owned"] == []


def test_upload_binary_data_with_txt_name_is_rejected(login):
    alice = login("alice")
    response = upload(alice, "fake.txt", b"\xff\xfe\x00\x81binary")
    assert response.status_code == 400
    assert "UTF-8" in response.json()["detail"]


def test_upload_empty_file_is_rejected(login):
    alice = login("alice")
    for filename in ["empty.txt", "empty.md"]:
        response = upload(alice, filename, b"")
        assert response.status_code == 400
        assert response.json()["detail"] == "The file is empty."
    assert alice.get("/api/documents").json()["owned"] == []


def test_upload_without_a_file_is_rejected(login):
    alice = login("alice")
    assert alice.post("/api/documents/upload").status_code == 422


def test_upload_requires_login(anonymous):
    assert upload(anonymous, "notes.txt", b"hi").status_code == 401
