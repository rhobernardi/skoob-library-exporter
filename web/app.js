/* Front of skoob-exporter: one page that talks to the local API in server/app.py.
   No framework and no build step, so the packaged executable only ships these files. */
const TEXTS = window.WEB_TEXTS;
// How often the page looks at out/ again, in milliseconds
const FILES_REFRESH_MS = 10000;

const state = {
  lang: "pt",
  info: null,
  session: null,
  job: null,
  jobTimer: null,
  clipboardTimer: null,
  filesTimer: null,
  logged: null
};

// Returns the text of one key in the current language, filling {placeholders}
function t(key, vars = {}) {
  const table = TEXTS[state.lang] || TEXTS.pt;
  let text = table[key] || TEXTS.en[key] || key;
  for (const [name, value] of Object.entries(vars)) {
    text = text.split(`{${name}}`).join(value);
  }
  return text;
}

// Shortcut for getElementById
function el(id) {
  return document.getElementById(id);
}

// Talks to the API and never throws: a dead server becomes {ok: false}
async function api(path, body) {
  const options = body === undefined
    ? { cache: "no-store" }
    : {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body)
      };
  try {
    const response = await fetch(path, options);
    return await response.json();
  } catch (err) {
    return { ok: false, error: "network" };
  }
}

// Turns an API error code into a sentence of the current language
function errorText(code) {
  return t(`error.${code || "unknown"}`);
}

// Shows one message above the page, or hides the banner when the text is empty
function setBanner(text) {
  const banner = el("banner");
  banner.textContent = text || "";
  banner.hidden = !text;
}

// Fills every fixed label of the page and marks the chosen language
function applyStatic() {
  document.documentElement.lang = state.lang === "pt" ? "pt-BR" : "en";
  document.querySelectorAll(".lang").forEach((button) => {
    button.classList.toggle("active", button.dataset.lang === state.lang);
  });
  el("login-title").textContent = t("login.title");
  el("login-intro").textContent = t("login.intro");
  el("email-label").textContent = t("login.email");
  el("password-label").textContent = t("login.password");
  el("password-submit").textContent = t("login.enter");
  el("tab-password").textContent = t("login.tabPassword");
  el("tab-token").textContent = t("login.tabToken");
  el("advanced-help").textContent = t("login.advancedTitle");
  // The guide sentence carries one link, opened in a new window beside the local page
  const guide = el("advanced-guide");
  const guideLink = document.createElement("a");
  guideLink.href = t("login.guideUrl");
  guideLink.target = "_blank";
  guideLink.rel = "noopener";
  guideLink.textContent = t("login.guideLink");
  guide.textContent = "";
  guide.append(t("login.advancedBefore"), guideLink, t("login.advancedAfter"));
  el("open-skoob").textContent = t("login.openSkoob");
  el("paste-token").textContent = t("login.paste");
  el("token-label").textContent = t("login.tokenLabel");
  el("token-submit").textContent = t("login.useToken");
  el("action-check").textContent = t("action.check");
  el("action-both").textContent = t("action.both");
  el("repo-label").textContent = t("footer.repo");
  el("files-title").textContent = t("files.title");
  el("logout").textContent = t("footer.logout");
  el("quit").textContent = t("footer.quit");
  el("footer-note").textContent = t("footer.note");
  renderSession();
  renderJob(state.job);
}

// Shows one login panel and hides the other, so the card keeps only what matters now
function showTab(name) {
  document.querySelectorAll(".tab").forEach((button) => {
    const active = button.dataset.tab === name;
    button.classList.toggle("active", active);
    button.setAttribute("aria-selected", active ? "true" : "false");
  });
  el("panel-password").hidden = name !== "password";
  el("panel-token").hidden = name !== "token";
}

// Formats a size in bytes as the kilobytes the page shows
function formatSize(bytes) {
  return String(Math.max(1, Math.round((bytes || 0) / 1024)));
}

// Draws the login or the menu, depending on the session of the server
function renderSession() {
  const session = state.session;
  if (!session) {
    return;
  }
  const logged = Boolean(session.logged_in);
  // A login finished by the clipboard watch or by the password tab clears the error
  // that an earlier attempt left above the cards
  if (logged && state.logged === false) {
    setBanner("");
  }
  state.logged = logged;
  el("login").hidden = logged;
  el("app").hidden = !logged;
  el("logout").hidden = !logged;
  if (!logged) {
    return;
  }
  const userLine = el("user-line");
  const user = session.username || session.email || "";
  userLine.textContent = "";
  userLine.append(t("app.hello"), " ");
  const tag = document.createElement("em");
  tag.textContent = user.startsWith("@") ? user : `@${user}`;
  userLine.append(tag);
  el("expires-line").textContent = session.expires
    ? t("app.expires", { date: new Date(session.expires).toLocaleString() })
    : "";
  renderFiles(session.files || {});
}

// Lists the output files that exist, each one with its download link
function renderFiles(files) {
  const list = el("files");
  list.innerHTML = "";
  const entries = [
    { key: "json", info: files.json },
    { key: "csv", info: files.csv }
  ].filter((entry) => entry.info && entry.info.exists);
  if (!entries.length) {
    const item = document.createElement("li");
    item.className = "muted";
    item.textContent = t("files.empty");
    list.append(item);
    return;
  }
  for (const { key, info } of entries) {
    const item = document.createElement("li");
    const name = document.createElement("span");
    name.textContent = `${info.name} · ${t("files.size", { size: formatSize(info.size) })}`;
    const link = document.createElement("a");
    link.href = `/api/download/${key}`;
    link.setAttribute("download", "");
    link.textContent = t("files.download");
    item.append(name, link);
    list.append(item);
  }
}

// Draws the progress bar, the status line and the result of the last check
function renderJob(job) {
  const wrap = el("progress-wrap");
  const bar = el("progress-bar");
  const line = el("progress-line");
  const status = el("job-status");
  const result = el("job-result");
  result.hidden = true;
  result.innerHTML = "";
  status.className = "status";
  if (!job || job.state === "idle") {
    wrap.hidden = true;
    status.textContent = "";
    return;
  }
  if (job.state === "running") {
    wrap.hidden = false;
    const total = job.total || 0;
    const percent = total ? Math.round((job.done / total) * 100) : 0;
    bar.style.width = job.mode === "check" ? "100%" : `${percent}%`;
    line.textContent = job.mode === "check"
      ? ""
      : (total ? t("job.book", { done: job.done, total, book: job.book || "" }) : t("job.starting"));
    status.textContent = t("job.running");
    return;
  }
  wrap.hidden = (job.state !== "done" || !job.result);
  if (job.state === "done" && job.result) {
    // The bar stops where it is: a finished check must not look like it is still reading
    bar.style.width = "100%";
    line.textContent = "";
    const rows = [
      ["result.shelf", job.result.shelf],
      ["result.indatabase", job.result.in_database],
      ["result.tofetch", job.result.to_fetch],
      ["result.withoutisbn", job.result.without_isbn]
    ];
    for (const [key, value] of rows) {
      const item = document.createElement("li");
      item.textContent = t(key, { value });
      result.append(item);
    }
    result.hidden = false;
  }
  if (job.state === "error") {
    status.className = "status error";
    status.textContent = t("job.failed", { error: errorText(job.error) });
    return;
  }
  status.textContent = t("job.done");
}

// Reloads the session, which also refreshes the file list
async function refreshSession() {
  state.session = await api("/api/session");
  renderSession();
}

// Looks at out/ every 10 seconds: the checkpoint of a long export grows the JSON,
// so the size and the download link follow the folder without a page reload
function watchFiles() {
  clearInterval(state.filesTimer);
  state.filesTimer = setInterval(async () => {
    const session = await api("/api/session");
    // The program was closed: stop asking a server that is not there anymore
    if (session.error === "network") {
      clearInterval(state.filesTimer);
      return;
    }
    state.session = session;
    renderSession();
  }, FILES_REFRESH_MS);
}

// Asks the server for the running job until it finishes
function pollJob() {
  clearTimeout(state.jobTimer);
  state.jobTimer = setTimeout(async () => {
    const job = await api("/api/job");
    state.job = job;
    renderJob(job);
    if (job.state === "running") {
      pollJob();
      return;
    }
    await refreshSession();
  }, 800);
}

// Starts one of the four actions and begins following it
async function startMode(mode) {
  setBanner("");
  const response = await api("/api/export", { mode });
  if (!response.ok) {
    setBanner(errorText(response.error));
    return;
  }
  state.job = response.job;
  renderJob(response.job);
  pollJob();
}

// Follows the clipboard watch started on the server
function pollClipboard() {
  clearTimeout(state.clipboardTimer);
  state.clipboardTimer = setTimeout(async () => {
    const clipboard = await api("/api/clipboard");
    if (clipboard.state === "watching") {
      el("clipboard-status").textContent = t("clipboard.watching");
      pollClipboard();
      return;
    }
    if (clipboard.state === "found") {
      el("clipboard-status").textContent = t("clipboard.found");
      await refreshSession();
      return;
    }
    el("clipboard-status").textContent = t("clipboard.timeout");
  }, 700);
}

// Asks the server to watch the Windows clipboard for the copied Cookie
async function watchClipboard() {
  const response = await api("/api/clipboard/start", {});
  if (!response.ok) {
    el("clipboard-status").textContent = errorText(response.error);
    return;
  }
  el("clipboard-status").textContent = t("clipboard.watching");
  pollClipboard();
}

// Opens the Skoob login page and, on Windows, starts the clipboard watch in the same click
function openSkoob() {
  window.open("https://www.skoob.com.br/pt/login", "_blank", "noopener");
  if (state.info && state.info.platform === "windows") {
    watchClipboard();
  }
}

// Copies the clipboard text into the box, so it can be sent as a token
async function pasteToken() {
  try {
    el("token").value = await navigator.clipboard.readText();
    el("clipboard-status").textContent = t("clipboard.pasted");
  } catch (err) {
    el("clipboard-status").textContent = t("clipboard.denied");
  }
}

// Sends the password form; the server does the request to Skoob and keeps the token
async function submitPassword(event) {
  event.preventDefault();
  setBanner("");
  const response = await api("/api/login/password", {
    email: el("email").value.trim(),
    password: el("password").value
  });
  el("password").value = "";
  if (!response.ok) {
    setBanner(errorText(response.error));
    return;
  }
  state.session = response.session;
  renderSession();
  if (!response.profile_ok) {
    setBanner(t("error.profile"));
  }
}

// Sends the pasted Cookie or token
async function submitToken() {
  setBanner("");
  const response = await api("/api/login/token", { value: el("token").value });
  if (!response.ok) {
    setBanner(errorText(response.error));
    return;
  }
  el("token").value = "";
  state.session = response.session;
  renderSession();
}

// Switches the language of the page and of the server
async function chooseLanguage(language) {
  if (language === state.lang) {
    return;
  }
  const response = await api("/api/language", { language });
  state.lang = (response.state && response.state.language) || language;
  applyStatic();
}

// Leaves the session: the server forgets the token and the page shows the login card again
async function logout() {
  setBanner("");
  const response = await api("/api/logout", {});
  if (!response.ok) {
    setBanner(errorText(response.error));
    return;
  }
  state.session = response.session;
  renderSession();
}

// Stops the local server; the page stops answering right after this
async function quit() {
  el("footer-note").textContent = t("footer.closed");
  await api("/api/shutdown", {});
  document.body.classList.add("closed");
  // The browser may refuse to close a tab it did not open from a link, so the footer
  // note tells the user to close it by hand when window.close() does nothing
  window.close();
}

// Starts one action per button, both on the menu cards
function bindActions() {
  document.querySelectorAll("[data-mode]").forEach((button) => {
    button.addEventListener("click", () => startMode(button.dataset.mode));
  });
}

// Reads the state of the server and draws the first screen
async function boot() {
  state.info = await api("/api/state");
  state.lang = state.info.language || "pt";
  if (state.info.email) {
    el("email").value = state.info.email;
  }
  applyStatic();
  await refreshSession();
  watchFiles();

  document.querySelectorAll(".lang").forEach((button) => {
    button.addEventListener("click", () => chooseLanguage(button.dataset.lang));
  });
  document.querySelectorAll(".tab").forEach((button) => {
    button.addEventListener("click", () => showTab(button.dataset.tab));
  });
  el("password-form").addEventListener("submit", submitPassword);
  el("token-submit").addEventListener("click", submitToken);
  el("paste-token").addEventListener("click", pasteToken);
  el("open-skoob").addEventListener("click", openSkoob);
  el("logout").addEventListener("click", logout);
  el("quit").addEventListener("click", quit);
  bindActions();
}

boot();
