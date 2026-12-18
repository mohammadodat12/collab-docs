// Home page: list "My documents" and "Shared with me", create a new document, upload a file, delete one.
const ownedList = document.getElementById("owned-list");
const ownedEmpty = document.getElementById("owned-empty");
const sharedList = document.getElementById("shared-list");
const sharedEmpty = document.getElementById("shared-empty");
const errorBox = document.getElementById("error");
const createForm = document.getElementById("create-form");
const newTitle = document.getElementById("new-title");
const uploadForm = document.getElementById("upload-form");
const uploadFile = document.getElementById("upload-file");

function showError(message) {
  errorBox.textContent = message;
  errorBox.hidden = false;
}

function clearError() {
  errorBox.hidden = true;
}

// Builds one row of a list: a link to the document, the owner (for shared documents),
// the last-saved time, and a Delete button (only for the owner).
function buildRow(doc) {
  const row = document.createElement("li");

  const link = document.createElement("a");
  link.href = "/documents/" + doc.id;
  link.textContent = doc.title; // textContent, so a title can never be read as HTML
  row.appendChild(link);

  if (!doc.is_owner) {
    const owner = document.createElement("span");
    owner.className = "muted";
    owner.textContent = "Owner: " + doc.owner;
    row.appendChild(owner);
  }

  const time = document.createElement("span");
  time.className = "muted";
  time.textContent = "Last saved " + new Date(doc.updated_at).toLocaleString();
  row.appendChild(time);

  if (doc.is_owner) {
    const deleteButton = document.createElement("button");
    deleteButton.className = "danger";
    deleteButton.textContent = "Delete";
    deleteButton.addEventListener("click", () => deleteDocument(doc));
    row.appendChild(deleteButton);
  }
  return row;
}

async function loadDocuments() {
  try {
    const data = await api("GET", "/api/documents");
    ownedList.replaceChildren(...data.owned.map(buildRow));
    ownedEmpty.hidden = data.owned.length > 0;
    sharedList.replaceChildren(...data.shared.map(buildRow));
    sharedEmpty.hidden = data.shared.length > 0;
  } catch (err) {
    showError(err.message);
  }
}

async function deleteDocument(doc) {
  if (!confirm('Delete "' + doc.title + '"? This cannot be undone.')) {
    return;
  }
  clearError();
  try {
    await api("DELETE", "/api/documents/" + doc.id);
    await loadDocuments();
  } catch (err) {
    showError(err.message);
  }
}

createForm.addEventListener("submit", async (event) => {
  event.preventDefault(); // stop the browser from reloading the page
  clearError();
  try {
    const doc = await api("POST", "/api/documents", { title: newTitle.value });
    window.location.href = "/documents/" + doc.id; // open the new document in the editor
  } catch (err) {
    showError(err.message);
  }
});

// Upload: the server checks the file type and size and answers with a clear error if it is wrong.
uploadForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  clearError();
  const file = uploadFile.files[0];
  if (!file) {
    showError("Choose a .txt or .md file first.");
    return;
  }
  try {
    const doc = await apiUpload("/api/documents/upload", file);
    window.location.href = "/documents/" + doc.id; // open the imported document
  } catch (err) {
    showError(err.message);
  }
});

setupTopbar();
loadDocuments();
