// Home page: show who is logged in, and handle the logout button.
async function loadCurrentUser() {
  const user = await api("GET", "/api/me");
  document.getElementById("current-user").textContent = user.username;
}

document.getElementById("logout-button").addEventListener("click", async () => {
  await api("POST", "/api/logout");
  window.location.href = "/login";
});

loadCurrentUser();
