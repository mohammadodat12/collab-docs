// Editor page: load one document into Quill, autosave the text, rename with the title box.

// The page address is /documents/<id>, so the id is the last part of the path.
const docId = window.location.pathname.split("/").pop();

const errorBox = document.getElementById("error");
const documentArea = document.getElementById("document-area");
const titleInput = document.getElementById("title");
const saveStatus = document.getElementById("save-status");

const AUTOSAVE_DELAY_MS = 1000; // save one second after the user stops typing

let quill = null;
let savedTitle = "";   // the title the server has, so we can undo a bad rename
let saveTimer = null;  // the countdown to the next autosave
let changeCount = 0;   // goes up on every edit; tells us if more edits arrived during a save

function showError(message) {
  errorBox.textContent = message;
  errorBox.hidden = false;
}

function clearError() {
  errorBox.hidden = true;
}

// ---------- loading ----------

async function loadDocument() {
  let doc;
  try {
    doc = await api("GET", "/api/documents/" + docId);
  } catch (err) {
    showError(err.message); // for example "Document not found" or "You do not have access..."
    return;
  }

  documentArea.hidden = false;
  document.title = doc.title + " - Collab Docs";
  titleInput.value = doc.title;
  savedTitle = doc.title;

  if (doc.is_owner) {
    setupSharing(docId); // the share panel, see share.js
  } else {
    // Shared users can edit the text but not the title. The server enforces this too.
    titleInput.readOnly = true;
    const note = document.getElementById("shared-note");
    note.textContent = "Shared with you by " + doc.owner + ". You can edit the text, but only the owner can rename, share or delete.";
    note.hidden = false;
  }

  quill = new Quill("#editor", {
    theme: "snow",
    modules: {
      toolbar: [
        [{ header: [1, 2, 3, false] }],
        ["bold", "italic", "underline"],
        [{ list: "ordered" }, { list: "bullet" }],
      ],
    },
  });

  // Put the saved HTML into the editor. "silent" means: do not count this as an edit.
  quill.setContents(quill.clipboard.convert({ html: doc.content }), "silent");
  quill.history.clear(); // so Ctrl+Z cannot undo the loading and empty the document

  // Every time the user changes the text, plan an autosave.
  quill.on("text-change", (delta, oldDelta, source) => {
    if (source === "user") {
      scheduleSave();
    }
  });
}

// ---------- autosave ----------

function scheduleSave() {
  changeCount += 1;
  saveStatus.textContent = "Saving...";
  clearTimeout(saveTimer); // restart the countdown on every keystroke
  saveTimer = setTimeout(saveContent, AUTOSAVE_DELAY_MS);
}

async function saveContent() {
  saveTimer = null;
  const countWhenSaveStarted = changeCount;
  try {
    await api("PUT", "/api/documents/" + docId + "/content", { content: quill.root.innerHTML });
    // Only say "Saved" if the user did not type again while we were saving.
    if (changeCount === countWhenSaveStarted) {
      saveStatus.textContent = "Saved";
    }
    clearError();
  } catch (err) {
    saveStatus.textContent = "Not saved";
    showError("Could not save: " + err.message);
  }
}

// If the user leaves the page during the one-second wait, save right away.
// "keepalive" lets the request finish even though the page is closing.
window.addEventListener("pagehide", () => {
  if (saveTimer !== null) {
    clearTimeout(saveTimer);
    fetch("/api/documents/" + docId + "/content", {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ content: quill.root.innerHTML }),
      keepalive: true,
    });
  }
});

// ---------- rename ----------

// "change" fires when the user presses Enter or clicks away from the title box.
titleInput.addEventListener("change", async () => {
  if (titleInput.value === savedTitle) {
    return;
  }
  saveStatus.textContent = "Saving...";
  try {
    const doc = await api("PATCH", "/api/documents/" + docId, { title: titleInput.value });
    savedTitle = doc.title;
    titleInput.value = doc.title;
    document.title = doc.title + " - Collab Docs";
    clearError();
    if (saveTimer === null) {
      saveStatus.textContent = "Saved";
    }
  } catch (err) {
    titleInput.value = savedTitle; // put the old title back
    saveStatus.textContent = saveTimer === null ? "Saved" : "Saving...";
    showError("Could not rename: " + err.message);
  }
});

setupTopbar();
loadDocument();
