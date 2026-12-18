// Share panel on the editor page. Only the owner sees it (editor.js calls setupSharing).

function setupSharing(docId) {
  const panel = document.getElementById("share-panel");
  const form = document.getElementById("share-form");
  const usernameInput = document.getElementById("share-username");
  const shareError = document.getElementById("share-error");
  const shareList = document.getElementById("share-list");
  const shareEmpty = document.getElementById("share-empty");
  const sharesUrl = "/api/documents/" + docId + "/shares";

  function showShareError(message) {
    shareError.textContent = message;
    shareError.hidden = false;
  }

  // Ask the server who has access and redraw the list.
  async function loadShares() {
    const shares = await api("GET", sharesUrl);
    shareList.replaceChildren();
    for (const share of shares) {
      const row = document.createElement("li");

      const name = document.createElement("span");
      name.textContent = share.username + " (can edit)";
      name.style.flex = "1";
      row.appendChild(name);

      const removeButton = document.createElement("button");
      removeButton.className = "danger";
      removeButton.textContent = "Remove access";
      removeButton.addEventListener("click", () => removeShare(share));
      row.appendChild(removeButton);

      shareList.appendChild(row);
    }
    shareEmpty.hidden = shares.length > 0;
  }

  async function removeShare(share) {
    shareError.hidden = true;
    try {
      await api("DELETE", sharesUrl + "/" + share.user_id);
      await loadShares();
    } catch (err) {
      showShareError(err.message);
    }
  }

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    shareError.hidden = true;
    try {
      await api("POST", sharesUrl, { username: usernameInput.value });
      usernameInput.value = "";
      await loadShares();
    } catch (err) {
      showShareError(err.message); // for example: There is no user called "dave"
    }
  });

  panel.hidden = false;
  loadShares().catch((err) => showShareError(err.message));
}
