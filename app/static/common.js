// Small helpers used by every page.

// Calls the backend with JSON and returns the parsed answer.
// If the server answers with an error, it throws an Error with the server's message.
async function api(method, url, body) {
  const options = { method: method, headers: {} };
  if (body !== undefined) {
    options.headers["Content-Type"] = "application/json";
    options.body = JSON.stringify(body);
  }
  const response = await fetch(url, options);
  return readResponse(response);
}

// Sends one file to the backend (used for uploads). Same error handling as api().
async function apiUpload(url, file) {
  const form = new FormData();
  form.append("file", file);
  // No Content-Type header here: the browser sets the right one for a file upload.
  const response = await fetch(url, { method: "POST", body: form });
  return readResponse(response);
}

// Turns the server's answer into data, or throws an Error with a readable message.
async function readResponse(response) {
  if (response.status === 401) {
    // Not logged in (or the session expired): go to the login screen.
    if (window.location.pathname !== "/login") {
      window.location.href = "/login";
    }
    throw new Error("Not logged in");
  }

  const data = await response.json().catch(() => null);
  if (!response.ok) {
    const message = data && typeof data.detail === "string" ? data.detail : "Something went wrong";
    throw new Error(message);
  }
  return data;
}

// Shows the logged-in user in the top bar and wires up the "Log out" button.
// Returns the user, so pages can use it.
async function setupTopbar() {
  const user = await api("GET", "/api/me");
  document.getElementById("current-user").textContent = user.username;
  document.getElementById("logout-button").addEventListener("click", async () => {
    await api("POST", "/api/logout");
    window.location.href = "/login";
  });
  return user;
}
