// Home page: list my documents, create a new one, delete one.
const ownedList = document.getElementById("owned-list");
const ownedEmpty = document.getElementById("owned-empty");
const errorBox = document.getElementById("error");
const createForm = document.getElementById("create-form");
const newTitle = document.getElementById("new-title");

function showError(message) {
  errorBox.textContent = message;
  errorBox.hidden = false;
}

function clearError() {
  errorBox.hidden = true;
}

// Builds one row of the list: a link to the document, the last-saved time, and a Delete button.
function buildRow(doc) {
  const row = document.createElement("li");

  const link = document.createElement("a");
  link.href = "/documents/" + doc.id;
  link.textContent = doc.title; // textContent, so a title can never be read as HTML
  row.appendChild(link);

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

setupTopbar();
loadDocuments();
