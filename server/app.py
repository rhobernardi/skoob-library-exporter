"""Local site of skoob-exporter: the web front and the JSON API it talks to.

Only the standard library is used, so the executable needs nothing new. The
engine (skoob_exporter.py) arrives as a module object in run_server(); this
package never imports it, because the program is __main__ when it starts and a
plain import would create a second copy of its globals.

The API answers with machine codes ({"ok": false, "error": "invalid_token"})
and the page translates them in web/i18n.js, so no user text is written here.
"""

import json
import logging
import os
import sys
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

from texts import t

# --- CONSTANTS ---
STATIC_TYPES = {
    "index.html": "text/html; charset=utf-8",
    "app.js": "text/javascript; charset=utf-8",
    "i18n.js": "text/javascript; charset=utf-8",
    "styles.css": "text/css; charset=utf-8",
}
CLIPBOARD_POLL_SECONDS = 0.5
CLIPBOARD_WAIT_SECONDS = 120
MAX_REQUEST_BYTES = 1024 * 1024
DEFAULT_LANGUAGE = "pt"
# The address of env-template is a sample of the format, not a login of the user
EMAIL_PLACEHOLDER = "your_email@email.com"
EXPORT_MODES = ("check", "json", "csv", "both")


# --- FRONT FILES ---
# Finds web/ next to the engine, or inside the folder PyInstaller unpacks
# A build made before the destination was fixed unpacked the files loose in that folder,
# so the folder itself is the second choice
def web_folder() -> str:
    base = getattr(sys, "_MEIPASS", None) or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    unpacked = os.path.join(base, "web")
    if os.path.isdir(unpacked):
        return unpacked
    return base


# Describes one output file for the page, without reading its content
def file_info(path) -> dict:
    if not path or not os.path.exists(path):
        return {"exists": False}
    stat = os.stat(path)
    return {
        "exists": True,
        "name": os.path.basename(path),
        "size": stat.st_size,
        "modified": int(stat.st_mtime * 1000),
    }


# --- APPLICATION STATE ---
# Keeps everything the page asks for: language, session, job and clipboard
# The engine globals (TOKEN_CLIENT, EMAIL, USERID) stay in the engine module
class App:
    def __init__(self, engine):
        self.engine = engine
        self.lock = threading.Lock()
        self.language = engine.normalize_language(engine.LANGUAGE) or DEFAULT_LANGUAGE
        self.profile = {}
        self.job = self.empty_job()
        self.clipboard = {"state": "idle", "error": None}

    # Job object of an idle server, also used to reset the state of a new one
    def empty_job(self) -> dict:
        return {"state": "idle", "mode": None, "done": 0, "total": 0, "book": None, "error": None, "result": None}

    # What the page needs before drawing anything
    def state(self) -> dict:
        return {
            "language": self.language,
            "platform": "windows" if os.name == "nt" else "other",
            "has_token": self.has_token(),
            "email": self.saved_email(),
        }

    # E-mail of the env file, unless it is still the sample of env-template
    def saved_email(self) -> str:
        email = (self.engine.EMAIL or "").strip()
        return "" if email.lower() == EMAIL_PLACEHOLDER else email

    # Tells if the env file holds a token whose expiration is in the future
    def has_token(self) -> bool:
        return bool(self.engine.TOKEN_CLIENT and self.engine.is_token_active(self.engine.TOKEN_CLIENT))

    # Switches the language of the page, of the engine texts and of the env file
    def set_language(self, language) -> dict:
        chosen = self.engine.normalize_language(language) or DEFAULT_LANGUAGE
        self.language = chosen
        self.engine.set_language(chosen)
        self.engine.save_env_value("LANGUAGE", chosen)
        return self.state()

    # Reads the profile once per token and stores the code and the name of the user
    # The API wins over the env file, exactly like the terminal login does
    def load_profile(self, token) -> dict:
        if not token:
            self.profile = {}
            return {}
        profile = self.engine.get_profile_from_api(token) or {}
        self.profile = profile
        if profile.get("userid"):
            self.engine.USERID = profile["userid"]
            self.engine.save_env_value("USERID", profile["userid"])
        if profile.get("username"):
            self.engine.SKOOB_USERNAME = profile["username"]
            self.engine.save_env_value("SKOOB_USERNAME", profile["username"])
        self.engine.refresh_output_files()
        return profile

    # Session of the page: who is logged in and which files already exist
    def session(self) -> dict:
        token = self.engine.TOKEN_CLIENT
        logged_in = self.has_token()
        if logged_in and not self.profile:
            self.load_profile(token)
        expiration = self.engine.token_expiration(token) if token else None
        return {
            "logged_in": logged_in,
            "profile_ok": bool(self.profile),
            "email": self.saved_email(),
            "username": self.engine.SKOOB_USERNAME or "",
            "userid": self.engine.USERID or "",
            "expires": expiration.isoformat() if expiration else None,
            "files": self.files(),
        }

    # Both output files, described for the download list
    def files(self) -> dict:
        return {
            "json": file_info(self.engine.SKOOB_JSON_DATA_FILE),
            "csv": file_info(self.engine.GOODREADS_CSV_FILE),
        }

    # Keeps a token that already proved to be valid: env file, memory and profile
    def accept_token(self, token, email=None) -> dict:
        if email:
            self.engine.EMAIL = email
            self.engine.save_env_value("EMAIL", email)
        self.engine.TOKEN_CLIENT = token
        self.engine.save_token_client(token)
        # A password left in the env file must not survive a successful login
        self.engine.clear_saved_password()
        self.profile = {}
        profile = self.load_profile(token)
        return {"ok": True, "session": self.session(), "profile_ok": bool(profile)}

    # Logs in with the account password, which the server sends to the Skoob API
    # The password exists only in this request: it is never written to the disk
    def login_password(self, email, password) -> dict:
        email = (email or "").strip()
        if not email or not password:
            return {"ok": False, "error": "missing_fields"}
        token = self.engine.login_with_password(email=email, password=password)
        if not token:
            return {"ok": False, "error": "bad_credentials"}
        return self.accept_token(token, email=email)

    # Accepts the whole Cookie header copied from DevTools, or the bare token
    def login_token(self, value) -> dict:
        token = self.engine.extract_token_client(value or "")
        if not self.engine.valid_token_client(token):
            return {"ok": False, "error": "invalid_token"}
        return self.accept_token(token)

    # Forgets the session: the token leaves the memory and the env file, so the page
    # goes back to the login card and the next run asks for the login again
    def logout(self) -> dict:
        with self.lock:
            if self.job.get("state") == "running":
                return {"ok": False, "error": "busy"}
            self.engine.TOKEN_CLIENT = None
            self.engine.save_env_value("TOKEN_CLIENT", "")
            self.profile = {}
            self.job = self.empty_job()
        return {"ok": True, "session": self.session()}

    # Watches the Windows clipboard, like the terminal flow does, until a token shows up
    def start_clipboard(self) -> dict:
        if os.name != "nt":
            return {"ok": False, "error": "clipboard_unsupported"}
        with self.lock:
            if self.clipboard.get("state") == "watching":
                return {"ok": True, "clipboard": self.clipboard}
            self.clipboard = {"state": "watching", "error": None}
        threading.Thread(target=self.watch_clipboard, daemon=True).start()
        return {"ok": True, "clipboard": self.clipboard}

    # Polls the clipboard until a valid token is copied or the wait runs out
    def watch_clipboard(self) -> None:
        deadline = time.monotonic() + CLIPBOARD_WAIT_SECONDS
        last_seen = None
        while time.monotonic() < deadline:
            copied = self.engine.read_clipboard_text()
            if copied and copied != last_seen:
                last_seen = copied
                token = self.engine.extract_token_client(copied)
                if self.engine.is_token_active(token):
                    self.accept_token(token)
                    self.clipboard = {"state": "found", "error": None}
                    return
            time.sleep(CLIPBOARD_POLL_SECONDS)
        self.clipboard = {"state": "timeout", "error": None}

    # Counts the shelf and the records already fetched, without writing anything
    def check_database(self) -> dict:
        profile, _old_by_edition, entries, to_fetch = self.engine.plan_database()
        books = self.engine.deduplicate_books(entries)
        missing = [book for book in books if not self.engine.isbn_key(book)]
        return {
            "shelf": profile.get("total_items", 0),
            "in_database": len(books) - len(to_fetch),
            "to_fetch": len(to_fetch),
            "without_isbn": len(missing),
        }

    # Starts one export in the background, so the page keeps answering while it runs
    def start_export(self, mode) -> dict:
        if mode not in EXPORT_MODES:
            return {"ok": False, "error": "unknown_mode"}
        with self.lock:
            if self.job.get("state") == "running":
                return {"ok": False, "error": "busy"}
            self.job = self.empty_job()
            self.job["mode"] = mode
            self.job["state"] = "running"
        threading.Thread(target=self.run_export, args=(mode,), daemon=True).start()
        return {"ok": True, "job": self.job}

    # Called by the engine once per book, so the page can draw a progress bar
    def progress(self, done, total, book=None) -> None:
        self.job["done"] = done
        self.job["total"] = total
        self.job["book"] = book

    # Runs the chosen mode and records the end of it, whatever it is
    def run_export(self, mode) -> None:
        try:
            if mode == "check":
                self.job["result"] = self.check_database()
            elif mode == "json":
                self.engine.build_skoob_json(progress=self.progress)
            elif mode == "csv":
                self.engine.build_goodreads_csv(progress=self.progress)
            else:
                self.engine.build_goodreads_csv(progress=self.progress)
            self.job["state"] = "done"
        except BaseException as err:
            # The page shows a short code and the console keeps the real reason, which
            # is where a Python error belongs instead of a traceback in the browser
            logging.error("%s: %s", err.__class__.__name__, err)
            self.job["state"] = "error"
            self.job["error"] = "server_error"
            self.job["detail"] = f"{err.__class__.__name__}: {err}"
        self.job["book"] = None
        self.job["files"] = self.files()


# --- HTTP ---
# Serves one request; every route is a small function of App, so this class is thin
class Handler(BaseHTTPRequestHandler):
    app = None
    server_version = "skoob-exporter"

    # The page talks often and it is all local: only errors reach the console
    def log_message(self, fmt, *args):
        pass

    # Refuses a POST that comes from another site, which would drive the program
    def same_origin(self) -> bool:
        origin = self.headers.get("Origin")
        if not origin:
            return True
        return origin == f"http://{self.headers.get('Host', '')}"

    # Reads the JSON body of a POST, or None when it is missing or too large
    def read_body(self):
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            return None
        if length <= 0 or length > MAX_REQUEST_BYTES:
            return None
        try:
            return json.loads(self.rfile.read(length).decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            return None

    # Sends one JSON answer, always without cache
    def send_json(self, data, status=200) -> None:
        payload = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(payload)

    # Sends one file of web/, and 404 for anything else
    def send_file(self, path) -> None:
        name = "index.html" if path in ("", "/") else path.lstrip("/")
        if name not in STATIC_TYPES:
            return self.send_json({"ok": False, "error": "not_found"}, 404)
        try:
            with open(os.path.join(web_folder(), name), "rb") as handle:
                payload = handle.read()
        except OSError:
            return self.send_json({"ok": False, "error": "web_folder_missing"}, 500)
        self.send_response(200)
        self.send_header("Content-Type", STATIC_TYPES[name])
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(payload)

    # Sends an output file as a download, and 404 when it was not generated yet
    def send_download(self, path) -> None:
        if not path or not os.path.exists(path):
            return self.send_json({"ok": False, "error": "missing_file"}, 404)
        with open(path, "rb") as handle:
            payload = handle.read()
        self.send_response(200)
        self.send_header("Content-Type", "application/octet-stream")
        self.send_header("Content-Disposition", f'attachment; filename="{os.path.basename(path)}"')
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(payload)

    # Routes one /api call, with or without a body
    def handle_api(self, path, body):
        app = self.app
        try:
            if body is None and path in ("/api/state", "/api/session", "/api/job", "/api/clipboard"):
                if path == "/api/state":
                    return self.send_json(app.state())
                if path == "/api/session":
                    return self.send_json(app.session())
                if path == "/api/job":
                    return self.send_json(app.job)
                return self.send_json(app.clipboard)
            if body is None and path == "/api/download/json":
                return self.send_download(app.engine.SKOOB_JSON_DATA_FILE)
            if body is None and path == "/api/download/csv":
                return self.send_download(app.engine.GOODREADS_CSV_FILE)
            if body is None:
                return self.send_json({"ok": False, "error": "not_found"}, 404)
            if path == "/api/language":
                return self.send_json({"ok": True, "state": app.set_language(body.get("language"))})
            if path == "/api/login/password":
                return self.send_json(app.login_password(body.get("email"), body.get("password")))
            if path == "/api/login/token":
                return self.send_json(app.login_token(body.get("value")))
            if path == "/api/logout":
                return self.send_json(app.logout())
            if path == "/api/clipboard/start":
                return self.send_json(app.start_clipboard())
            if path == "/api/export":
                return self.send_json(app.start_export(body.get("mode")))
            if path == "/api/shutdown":
                self.send_json({"ok": True})
                # The user said goodbye on the page: no key press is needed to close the console
                app.engine.CLOSED_FROM_PAGE = True
                threading.Thread(target=self.server.shutdown, daemon=True).start()
                return
            return self.send_json({"ok": False, "error": "not_found"}, 404)
        except Exception as err:
            logging.error("%s: %s", err.__class__.__name__, err)
            return self.send_json({"ok": False, "error": "server_error"}, 500)

    # Answers the page and its downloads
    def do_GET(self):
        path = urlparse(self.path).path
        if path.startswith("/api/"):
            return self.handle_api(path, None)
        return self.send_file(path)

    # Answers everything that changes state; a foreign site is refused first
    def do_POST(self):
        if not self.same_origin():
            return self.send_json({"ok": False, "error": "cross_origin"}, 403)
        body = self.read_body()
        if body is None:
            return self.send_json({"ok": False, "error": "bad_request"}, 400)
        return self.handle_api(urlparse(self.path).path, body)


# --- ENTRY POINT ---
# Serves the site on a free loopback port and opens it in the default browser
# Loopback only: nothing here is reachable from another machine
def run_server(engine, open_browser=True) -> None:
    app = App(engine)
    engine.set_language(app.language)
    engine.refresh_output_files()
    Handler.app = app
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    url = f"http://127.0.0.1:{server.server_address[1]}/"
    print()
    print(f"  {t('web.serving', url=url)}")
    if open_browser:
        try:
            opened = webbrowser.open_new_tab(url)
        except (OSError, webbrowser.Error):
            opened = False
        if not opened:
            print(f"  {t('web.no_browser', url=url)}")
    print()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        print(f"  {t('web.stopped')}")
