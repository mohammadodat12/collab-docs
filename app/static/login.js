// Login screen: show one button per user. Clicking a button logs in as that user.
const buttons = document.getElementById("user-buttons");
const errorBox = document.getElementById("error");

function showError(message) {
  errorBox.textContent = message;
  errorBox.hidden = false;
}

async function loginAs(username) {
  try {
    await api("POST", "/api/login", { username: username });
    window.location.href = "/";
  } catch (err) {
    showError(err.message);
  }
}

async function loadUsers() {
  try {
    const users = await api("GET", "/api/users");
    for (const user of users) {
      const button = document.createElement("button");
      button.textContent = user.username;
      button.addEventListener("click", () => loginAs(user.username));
      buttons.appendChild(button);
    }
  } catch (err) {
    showError(err.message);
  }
}

loadUsers();
