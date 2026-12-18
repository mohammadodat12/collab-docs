// Small helper used by every page.
// Calls the backend with JSON and returns the parsed answer.
// If the server answers with an error, it throws an Error with the server's message.
async function api(method, url, body) {
  const options = { method: method, headers: {} };
  if (body !== undefined) {
    options.headers["Content-Type"] = "application/json";
    options.body = JSON.stringify(body);
  }
  const response = await fetch(url, options);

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
