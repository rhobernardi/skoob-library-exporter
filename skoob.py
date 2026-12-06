import os
import re
import csv
import sys
import shutil
import jwt
import json
import time
import atexit
import random
import logging
import configs
import unicodedata
import requests
from tqdm import tqdm
from dotenv import load_dotenv
from datetime import datetime, timedelta, timezone

# Keeps the console window open when the packaged executable is started by a double click
def wait_before_closing():
    try:
        input("\nPress Enter to close...")
    except (EOFError, KeyboardInterrupt, ValueError):
        pass


# A packaged build changes to its own folder first, so .env and out/ sit next to skoob-library-exporter.exe
# The first run writes .env from the bundled env-template and stops for the credentials
if getattr(sys, "frozen", False):
    os.chdir(os.path.dirname(os.path.abspath(sys.executable)))
    if not os.path.exists(".env"):
        template = os.path.join(getattr(sys, "_MEIPASS", os.getcwd()), "env-template")
        try:
            shutil.copyfile(template, ".env")
        except OSError as err:
            print(f"Could not create .env next to the executable: {err}")
            wait_before_closing()
            exit(1)
        print("A new .env was created next to the executable.")
        print("Set EMAIL and PASSWORD (or TOKEN_CLIENT) in it and run again.")
        wait_before_closing()
        exit(0)

load_dotenv()

# --- CONSTANTS ---
EMAIL = os.getenv("EMAIL")
USERID = os.getenv("USERID")
SKOOB_USERNAME = os.getenv("SKOOB_USERNAME")
TOKEN_CLIENT = os.getenv("TOKEN_CLIENT")
PASSWORD = os.getenv("PASSWORD")

OUT_FOLDER = "out"
SKOOB_JSON_DATA_FILE = f"{OUT_FOLDER}/skoob-data-{USERID}.json"
GOODREADS_CSV_FILE = f"{OUT_FOLDER}/goodreads-library-{USERID}.csv"

SKOOB_HOME_URL = "https://www.skoob.com.br/pt/"
SKOOB_BOOK_URL = "https://www.skoob.com.br/pt/book/{bookid}"
SKOOB_API_URL = "https://prd-api.skoob.com.br"
SKOOB_BROWSER_PROFILE = ".skoob-browser"
SKOOB_BROWSER_HEADLESS = os.getenv("SKOOB_HEADLESS", "true").lower() != "false"
SKOOB_BROWSER_FALLBACK = os.getenv("SKOOB_BROWSER_FALLBACK", "false").lower() == "true"
SKOOB_CHALLENGE_TIMEOUT = 300000
SKOOB_REQUEST_DELAY = float(os.getenv("SKOOB_REQUEST_DELAY", "2"))
SKOOB_RETRY_INCOMPLETE_DAYS = int(os.getenv("SKOOB_RETRY_INCOMPLETE_DAYS", "7"))
SKOOB_API_RETRIES = 2
SKOOB_RETRY_DELAYS = (15, 30, 60, 120, 300)
SKOOB_RETRY_STATUS = (403, 429, 500, 502, 503, 504)


# --- FUNCTIONS ---
# Explains how the credentials have to be provided, then stops the run
# The login is not done in a browser window because Cloudflare blocks it
def login_required(reason):
    logging.critical(reason)
    logging.critical(f"Set {configs.RED}EMAIL{configs.RESET} and {configs.RED}PASSWORD{configs.RESET} in env file so the program logs in by itself, or paste the {configs.RED}TOKEN_CLIENT{configs.RESET} JWT of a logged in browser session.")
    logging.critical("One of them is mandatory: the login cannot be done in a browser window because Cloudflare blocks it.")
    exit(1)


# Initial checks
def check_config_status():
    global TOKEN_CLIENT, USERID, SKOOB_USERNAME
    logging.debug(f"Checking configs before start..")
    if not os.path.exists(OUT_FOLDER):
        logging.warning(f"Out folder {OUT_FOLDER}/ not found. Creating..")
        os.makedirs(OUT_FOLDER)
    if not TOKEN_CLIENT:
        logging.warning("TOKEN_CLIENT is not set in env file. Trying to log in with the account password..")
        TOKEN_CLIENT = login_with_password()
        if not TOKEN_CLIENT:
            login_required("TOKEN_CLIENT is not set in env file and the password login did not return a token.")
        save_token_client(TOKEN_CLIENT)
    if not valid_token_client(TOKEN_CLIENT):
        logging.warning("TOKEN_CLIENT is expired. Trying to log in again..")
        new_token = login_with_password()
        if not new_token:
            login_required("TOKEN_CLIENT is expired or not valid and the password login did not return a token.")
        TOKEN_CLIENT = new_token
        save_token_client(TOKEN_CLIENT)
    profile = get_profile_from_api(TOKEN_CLIENT)
    if profile.get("userid") and profile["userid"] != USERID:
        if USERID:
            logging.warning("USERID in env file does not match the logged in account, using the API value")
        USERID = profile["userid"]
        save_env_value("USERID", USERID)
    if profile.get("username") and profile["username"] != SKOOB_USERNAME:
        if SKOOB_USERNAME:
            logging.warning("SKOOB_USERNAME in env file does not match the logged in account, using the API value")
        SKOOB_USERNAME = profile["username"]
        save_env_value("SKOOB_USERNAME", SKOOB_USERNAME)
    if not USERID:
        logging.critical(f"USERID is not set in env file and could not be read from the API. Please, login using a browser and get the {configs.RED}USERID{configs.RESET} from your profile's URL.")
        exit(1)
    refresh_output_files()
    if not EMAIL:
        logging.critical(f"EMAIL is not set in env file. Please, add your {configs.RED}EMAIL{configs.RESET} to env file.")
        exit(1)
    logging.debug(f"Valid configs found. Proceeding..")


# Reads the expiration date of a JWT without checking its signature
# Returns None when the value is not a JWT or has no expiration date
def token_expiration(token):
    try:
        payload = jwt.decode(token, options={"verify_signature": False})
        exp_timestamp = payload.get("exp")
        if not exp_timestamp:
            return None
        return datetime.fromtimestamp(exp_timestamp, timezone.utc)
    except (jwt.InvalidTokenError, TypeError, ValueError):
        return None


# Tells if the token is a JWT whose expiration date is in the future
def is_token_active(token) -> bool:
    expiration = token_expiration(token)
    return expiration is not None and expiration > datetime.now(timezone.utc)


# Verifies if JWT token is expired before start
# WARNING: Just check its expiration, doesn't mean the token is valid for Skoob server
def valid_token_client(token) -> bool:
    try:
        payload = jwt.decode(token, options={"verify_signature": False})
        exp_timestamp = payload.get("exp")
        if exp_timestamp:
            current_timestamp = datetime.now(timezone.utc).timestamp()
            exp_date = datetime.fromtimestamp(exp_timestamp, timezone.utc)
            if current_timestamp > exp_timestamp:
                logging.error(f"Token expired! Expired at: {exp_date}")
                return False
            else:
                logging.debug(f"Token still active. Expires at: {exp_date}")
                return True
        else:
            logging.debug("No 'exp' claim found in this token")
            return False
    except jwt.InvalidTokenError:
        logging.debug(f"Token format is completely invalid")
        return False


def load_json_file(filename) -> json:
    if os.path.exists(filename):
        logging.info(f"Loading {configs.BLUE}{filename}{configs.RESET}..")
        try:
            with open(filename, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (json.JSONDecodeError, OSError) as err:
            logging.critical(f"Could not read {configs.BLUE}{filename}{configs.RESET}: {err}")
            logging.critical(f"Fix or delete the file and run again, nothing was changed")
            exit(1)
        logging.info(f"File loaded successfully")
        return data
    else:
        logging.warning(f"File {configs.BLUE}{filename}{configs.RESET} not found")
        return None


def save_json_file(filename, data):
    with open(filename, "w", encoding="utf-8") as f:
        logging.info(f"Saving {configs.GREEN}{filename}{configs.RESET}..")
        json.dump(data, f, indent=4, ensure_ascii=False)
        logging.info(f"File saved successfully")
    return


# --- BROWSER ---
# Cloudflare blocks plain requests on the book pages, so one Chromium instance is kept alive
# to solve the challenge once and then read the pages through its cookies
class SkoobBrowser:
    def __init__(self):
        self._playwright = None
        self._context = None
        self._page = None

    # Starts Chromium and solves the Cloudflare challenge on the home page
    def start(self, headless=None):
        if self._page is not None:
            return self
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            logging.critical(f"Playwright is not installed. Run {configs.RED}pip install -r requirements.txt{configs.RESET} and {configs.RED}python -m playwright install chromium{configs.RESET}.")
            exit(1)
        logging.info("Starting browser..")
        self._playwright = sync_playwright().start()
        self._context = self._playwright.chromium.launch_persistent_context(
            user_data_dir=SKOOB_BROWSER_PROFILE,
            headless=SKOOB_BROWSER_HEADLESS if headless is None else headless,
            locale="pt-BR",
            timezone_id="America/Sao_Paulo",
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
            args=["--disable-blink-features=AutomationControlled"]
        )
        self._page = self._context.pages[0] if self._context.pages else self._context.new_page()
        self._page.goto(SKOOB_HOME_URL, wait_until="domcontentloaded", timeout=60000)
        if not self._wait_cloudflare():
            logging.critical(f"Cloudflare is still asking for a human check. Run again with {configs.RED}SKOOB_HEADLESS=false{configs.RESET} and solve it in the browser window.")
            exit(1)
        logging.info(f"Browser is ready, reading the library..")
        return self

    # Tells if the loaded page is the real Skoob app, not a Cloudflare challenge
    def _is_skoob_page(self):
        try:
            return self._page.evaluate(
                """() => {
                    const onSkoob = location.hostname.endsWith("skoob.com.br");
                    const notChallenge = !/just a moment|um momento|attention required|verificando/i.test(document.title);
                    const hasApp = document.querySelectorAll('script[src*="_next/"]').length > 0;
                    return onSkoob && notChallenge && hasApp;
                }"""
            )
        except Exception:
            return False

    # Waits until the human solves the Cloudflare challenge in the visible window
    def _wait_cloudflare(self, timeout=SKOOB_CHALLENGE_TIMEOUT):
        waited = 0
        if not self._is_skoob_page():
            logging.info(f"Cloudflare challenge found, solve it in the browser window (waiting up to {timeout // 1000}s)..")
            if SKOOB_BROWSER_HEADLESS:
                logging.warning(f"The window is headless, so the challenge cannot be solved by hand. Run with {configs.RED}SKOOB_HEADLESS=false{configs.RESET} to see it.")
        while not self._is_skoob_page() and waited < timeout:
            self._page.wait_for_timeout(1000)
            waited += 1000
        if not self._is_skoob_page():
            logging.warning(f"Skoob page not loaded after {timeout // 1000}s")
            return False
        if waited:
            logging.info(f"Skoob page loaded after {waited / 1000}s")
        return True

    # Reads the Next.js RSC payload from inside the page: the same request made
    # outside the browser is blocked by Cloudflare, even with a cleared session
    def _get_rsc_payload(self, url) -> str:
        try:
            payload = self._page.evaluate(
                """async (url) => {
                    const response = await fetch(url, { headers: { RSC: "1" } });
                    const contentType = response.headers.get("content-type") || "";
                    if (!response.ok || !contentType.includes("text/x-component")) return "";
                    return await response.text();
                }""",
                f"{url}?_rsc=1"
            )
        except Exception as err:
            logging.debug(f"Could not read the RSC payload: {err}")
            return ""
        return payload or ""

    # Returns the book page, preferring the smaller Next.js RSC payload
    def get_book_page(self, bookid) -> str:
        if self._page is None:
            self.start()
        url = SKOOB_BOOK_URL.format(bookid=bookid)
        payload = self._get_rsc_payload(url)
        if payload:
            return payload
        logging.debug(f"RSC payload unavailable, loading the book page of {bookid} in the browser..")
        self._page.goto(url, wait_until="domcontentloaded", timeout=60000)
        self._wait_cloudflare()
        return self._page.content()

    # Closes the browser if it was started
    def close(self):
        if self._context is not None:
            logging.debug("Closing browser..")
            self._context.close()
            self._context = None
            self._page = None
        if self._playwright is not None:
            self._playwright.stop()
            self._playwright = None


BROWSER = SkoobBrowser()
atexit.register(BROWSER.close)


# Rewrites one variable in the .env file, keeping every other line untouched
def save_env_value(name, value) -> bool:
    path = ".env"
    line = f"{name}={value}"
    try:
        lines = []
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                lines = f.read().splitlines()
        for index, current in enumerate(lines):
            if current.strip().startswith(f"{name}="):
                lines[index] = line
                break
        else:
            lines.append(line)
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
    except OSError as err:
        logging.warning(f"Could not save the token to {path}: {err}")
        return False
    logging.info(f"{name} saved to {configs.BLUE}{path}{configs.RESET}")
    return True


# Saves the token with the name the program reads it from
def save_token_client(token) -> bool:
    return save_env_value("TOKEN_CLIENT", token)


# Turns any text into a lowercase piece that is safe for a file name
def safe_filename_part(value) -> str:
    text = unicodedata.normalize("NFKD", str(value or "")).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^A-Za-z0-9._-]+", "-", text).strip("-._").lower()


# Rebuilds the output file names, which are built at import time with USERID
def refresh_output_files():
    global SKOOB_JSON_DATA_FILE, GOODREADS_CSV_FILE
    name = safe_filename_part(SKOOB_USERNAME)
    suffix = f"{USERID}-{name}" if name else str(USERID)
    SKOOB_JSON_DATA_FILE = f"{OUT_FOLDER}/skoob-data-{suffix}.json"
    GOODREADS_CSV_FILE = f"{OUT_FOLDER}/goodreads-library-{suffix}.csv"


# Reads the code and the name of the logged in user from the API, so the values
# in the env file are only used when the API cannot be read
# Never logs the response values, only its keys when nothing is found
def get_profile_from_api(token) -> dict:
    if not token:
        return {}
    logging.info("Reading the user profile from the API..")
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Authorization": token,
        "Origin": "https://skoob.com.br",
        "Referer": "https://skoob.com.br/",
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "pt-BR,pt;q=0.9,en;q=0.8"
    }
    try:
        response = requests.get(url=f"{SKOOB_API_URL}/api/v1/user/me", headers=headers, timeout=60)
    except requests.exceptions.RequestException as err:
        logging.warning(f"Could not reach the user API: {err}")
        return {}
    if response.status_code != 200:
        logging.warning(f"The user API answered {response.status_code}")
        return {}
    try:
        data = response.json() or {}
    except ValueError:
        logging.error("The user API did not return JSON")
        return {}
    sources = [data]
    for key in ("user", "data"):
        if isinstance(data.get(key), dict):
            sources.append(data[key])
    profile = {}
    for source in sources:
        for key in ("id", "user_id", "userId", "_id"):
            if "userid" not in profile and source.get(key):
                profile["userid"] = str(source[key])
                logging.info(f"User code found in the API ({key})")
        for key in ("username", "nickname", "user_name", "slug"):
            if "username" not in profile and source.get(key):
                profile["username"] = str(source[key])
                logging.info(f"User name found in the API ({key})")
    if not profile:
        logging.warning(f"Nothing useful in the user API, keys returned: {sorted(data.keys())}")
    return profile


# Logs in with the account password, which the API accepts without Cloudflare
# One attempt only, so a wrong password does not risk a lockout
# Never logs the password or the token, only the expiration date
def login_with_password() -> str:
    if not EMAIL or not PASSWORD:
        logging.debug("EMAIL or PASSWORD not set, skipping the password login")
        return None
    logging.info("Logging in with the account password..")
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Origin": "https://skoob.com.br",
        "Referer": "https://skoob.com.br/",
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "pt-BR,pt;q=0.9,en;q=0.8",
        "Content-Type": "application/json",
        "platform-origin-login": "web"
    }
    try:
        response = requests.post(
            url=f"{SKOOB_API_URL}/api/v1/user/signin-by-password",
            json={"email": EMAIL, "password": PASSWORD},
            headers=headers,
            timeout=60
        )
    except requests.exceptions.RequestException as err:
        logging.warning(f"Could not reach the login API: {err}")
        return None
    if response.status_code == 404:
        logging.warning(f"The login API did not find this e-mail, check {configs.RED}EMAIL{configs.RESET} in env file")
        return None
    if response.status_code != 200:
        logging.warning(f"The login API answered {response.status_code}, check {configs.RED}EMAIL{configs.RESET} and {configs.RED}PASSWORD{configs.RESET} in env file")
        return None
    try:
        token = (response.json() or {}).get("token")
    except ValueError:
        logging.error("The login API did not return JSON")
        return None
    if not is_token_active(token):
        logging.warning("The login API did not return a valid token")
        return None
    logging.info(f"Logged in with the password, the token expires at {token_expiration(token)}")
    return token


# Requests any data of any url from skoob website
# Cloudflare answers 403/429 when it thinks the requests are too fast, so those
# answers are retried after a backoff instead of failing the whole book
def request_url(url, params={}, retries=0) -> requests.Response:
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Authorization": TOKEN_CLIENT,
        "Origin": "https://skoob.com.br",
        "Referer": "https://skoob.com.br/",
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "pt-BR,pt;q=0.9,en;q=0.8"
    }
    response = None
    for attempt in range(retries + 1):
        try:
            response = requests.get(url=url, params=params, headers=headers, timeout=200)
            response.raise_for_status()
            return response
        except requests.exceptions.Timeout as err:
            logging.warning(f"Timeout reached: {err}")
        except requests.exceptions.HTTPError as err:
            logging.error(f"Error found: {err}")
            logging.error(f"Server response: {response.text}")
            if response.status_code not in SKOOB_RETRY_STATUS:
                return None
        except Exception as err:
            logging.error(f"Unexpected error occurred: {err}")
            return None
        if attempt < retries:
            wait = SKOOB_RETRY_DELAYS[min(attempt, len(SKOOB_RETRY_DELAYS) - 1)] + random.uniform(0, 5)
            logging.warning(f"Skoob did not answer as expected, waiting {wait:.0f}s before retrying ({attempt + 1}/{retries})..")
            time.sleep(wait)
    logging.error(f"Giving up on {url} after {retries + 1} attempts")
    return None


# Reads the ISBN numbers from the book API, which is not behind Cloudflare
# Returns None when the API could not be read, so a blocked request is not
# mistaken for a book that has no ISBN
def get_isbn_from_api(bookid) -> dict:
    response = request_url(url=f"{SKOOB_API_URL}/api/v1/book/{bookid}", retries=SKOOB_API_RETRIES)
    if response is None:
        return None
    try:
        book = response.json()
    except ValueError:
        logging.error(f"Book API did not return JSON for {bookid}")
        return None
    isbn10 = book.get("isbn10") or ""
    isbn13 = book.get("isbn13") or ""
    if not isbn10 and not isbn13:
        return {}
    logging.debug(f"Found ISBN-10: {isbn10} / ISBN-13: {isbn13} in the API")
    return {"isbn10": isbn10, "isbn13": isbn13}


# Gets the book ISBN-10 and ISBN-13, from the API or from the book page
# Returns None when the source could not be read, so the caller does not erase
# an ISBN it already has with the empty strings of a failed request
def get_isbn(bookid, title="") -> dict:
    REGEX_ISBN10 = r'"isbn10":"([\dXx]+)"'
    REGEX_ISBN13 = r'"isbn13":"([\dXx]+)"'
    REGEX_ISBN = r"ISBN-\d+:\s*([\w]+)"
    logging.debug("Searching for ISBN numbers..")
    isbn_data = get_isbn_from_api(bookid=bookid)
    if isbn_data is None:
        logging.error(f"The book API could not be read for {bookid}, keeping the ISBN as it is")
        return None
    if isbn_data:
        return isbn_data
    # Some editions have no ISBN registered on Skoob, so the book page is only
    # read when the browser fallback is enabled: the page is behind Cloudflare
    if not SKOOB_BROWSER_FALLBACK:
        logging.warning(f"No ISBN registered for {title or bookid} ({bookid}), leaving it empty. Run with {configs.RED}SKOOB_BROWSER_FALLBACK=true{configs.RESET} to read the book page in a browser.")
        return {"isbn10": "", "isbn13": ""}
    logging.debug(f"ISBN not returned by the API, reading the book page of {bookid} in the browser..")
    page = BROWSER.get_book_page(bookid=bookid)
    isbn10_match = re.search(REGEX_ISBN10, page)
    isbn13_match = re.search(REGEX_ISBN13, page)
    if isbn10_match or isbn13_match:
        isbn10 = isbn10_match.group(1) if isbn10_match else ""
        isbn13 = isbn13_match.group(1) if isbn13_match else ""
        logging.debug(f"Found ISBN-10: {isbn10} / ISBN-13: {isbn13}")
        return {"isbn10": isbn10, "isbn13": isbn13}
    search = re.search(REGEX_ISBN, page)
    if not search:
        logging.warning(f"ISBN number not found for {bookid}")
        return {"isbn10": "", "isbn13": ""}
    isbn = search.group(1)
    logging.debug(f"Found ISBN-{len(isbn)}: {isbn}")
    return {
        "isbn10": isbn if len(isbn) == 10 else "",
        "isbn13": isbn if len(isbn) == 13 else ""
    }


# Gets individual book infos
def get_book_infos(bookid) -> json:
    logging.debug("Getting book info..")
    url = f"https://prd-api.skoob.com.br/api/v1/book/{bookid}/options"
    response = request_url(url=url, retries=SKOOB_API_RETRIES)
    if response is None:
        logging.error(f"The book options could not be read for {bookid}, leaving them empty")
        return {}
    try:
        return response.json()
    except ValueError:
        logging.error(f"The book options did not return JSON for {bookid}, leaving them empty")
        return {}


# Gets full profile with complete book list
def get_profile() -> json:
    bookshelf_url = "https://prd-api.skoob.com.br/api/v1/bookshelf"
    params = {
        "page": 1,
        "limit": 15000, # Gets one page with all books
        "bookshelf_type": "book",
        "user_id": USERID,
        "filter": "all",
        "search_type": "title"
    }
    logging.info(f"Fetching profile and book list from Skoob..")
    json = request_url(url=bookshelf_url, params=params).json()
    return json


# Basically checks if all books have ISBN
# Otherwise, prints a list of missing ones to add manually later
def is_json_complete(json) -> bool:
    if not json:
        return None
    logging.info(f"Performing integrity check to existing database..")
    books_without_isbn = [
        (book["title"], book["edition_id"], book["ISBN"], book["ISBN13"])
        for book in json["books"] if book.get("ISBN") == "" and book.get("ISBN13") == ""
    ]
    if len(books_without_isbn) != 0:
        logging.warning(f"Found {len(books_without_isbn)} books without ISBN: ")
        for title, edition_id, isbn, isbn13 in books_without_isbn:
            print(f"- {title} (Skoob id: {edition_id})")
        return False
    else:
        logging.info(f"All books have all information needed")
        return True


# Returns the ISBN that identifies a book, preferring the 13 digits one
def isbn_key(book) -> str:
    return (book.get("ISBN13") or book.get("ISBN") or "").strip()


# Renders one value for the change report, keeping empty values readable
def format_change_value(value) -> str:
    if value is None or value == "":
        return "(empty)"
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False)
    return str(value)


# Lists what changed in one record between the old file and the new data
# The fetch timestamp is left out: it changes on every refetch and hides the rest
def describe_book_changes(old, book) -> list:
    if old is None:
        return []
    changes = []
    for key in sorted(set(old) | set(book)):
        if key == "last_fetched_at":
            continue
        if old.get(key) != book.get(key):
            changes.append(f"{key}: {format_change_value(old.get(key))} -> {format_change_value(book.get(key))}")
    return changes


# Tells if a book record already has every information collected per book
# A book without ISBN stays incomplete on purpose: the API has no ISBN for that
# edition, so it is only looked up again after the retry window
def is_book_complete(book) -> bool:
    if not book:
        return False
    if not (book.get("ISBN") or book.get("ISBN13")):
        return False
    return all(key in book for key in ("reading_goal_year", "format", "reading_dates"))


# Tells if an incomplete book was already fetched inside the retry window
# Both answers were written, so an empty ISBN is the real answer for this edition
# and repeating the same two requests on every run only costs time
# A new edition on the bookshelf comes as a new record, which is fetched again
def was_recently_fetched(book) -> bool:
    fetched_at = book.get("last_fetched_at")
    if not fetched_at or SKOOB_RETRY_INCOMPLETE_DAYS <= 0:
        return False
    try:
        fetched = datetime.fromisoformat(fetched_at)
    except (TypeError, ValueError):
        return False
    if fetched.tzinfo is None:
        fetched = fetched.replace(tzinfo=timezone.utc)
    return datetime.now(timezone.utc) - fetched < timedelta(days=SKOOB_RETRY_INCOMPLETE_DAYS)


# Gets the ISBN and the options of one book and writes them into the record
# A failed request leaves the record untouched, so it stays incomplete and is
# tried again next run instead of freezing empty values as if they were answers
def fill_book_data(book) -> json:
    isbn_data = get_isbn(bookid=book['edition_id'], title=book.get('title', ''))
    if isbn_data is None:
        book.setdefault('ISBN', "")
        book.setdefault('ISBN13', "")
    else:
        book['ISBN'] = isbn_data['isbn10']
        book['ISBN13'] = isbn_data['isbn13']
    more_data = get_book_infos(bookid=book['edition_id'])
    if more_data:
        book['reading_goal_year'] = more_data.get('reading_goal_year')
        book['format'] = more_data.get('format')
        book['reading_dates'] = more_data.get('reading_dates')
    # Only a run where both answers arrived is dated: a failed request must be
    # tried again on the next run, not wait for the retry window
    if isbn_data is not None and more_data:
        book['last_fetched_at'] = datetime.now(timezone.utc).isoformat()
    return book


# Returns the edition id of a bookshelf item, also reading a nested edition
# A book without any of them cannot be fetched, so the caller skips it
def shelf_edition_id(book):
    edition_id = book.get("edition_id")
    if edition_id:
        return edition_id
    edition = book.get("edition")
    if isinstance(edition, dict):
        return edition.get("id")
    if isinstance(edition, (int, str)) and edition:
        return edition
    return None


# Tells the user what changed in the file, so a shelf edit is never silent
def report_database_changes(added, updated, removed):
    total = len(added) + len(updated) + len(removed)
    if total == 0:
        logging.info("No changes in the database")
        print("No changes: the database already matches the shelf.")
        return
    logging.info(f"Database changes: {len(added)} added, {len(updated)} updated, {len(removed)} removed")
    print(f"Database changes ({total}):")
    for title, edition_id in added:
        print(f" - {title} (Skoob id: {edition_id}) added")
    for title, edition_id, changes in updated:
        print(f" - {title} (Skoob id: {edition_id}) updated: {'; '.join(changes)}")
    for title, edition_id in removed:
        print(f" - {title} (Skoob id: {edition_id}) removed")


# Gets all information and builds the database in JSON format
# An existing file is updated instead of rebuilt: books already complete are kept
# without any request and only the missing ones are fetched again
# Books are matched by edition id and by ISBN, so a book whose edition changed on
# the website does not become a second copy of itself
def build_skoob_json() -> json:
    existing = load_json_file(SKOOB_JSON_DATA_FILE)
    existing_books = existing.get("books", []) if isinstance(existing, dict) else []
    old_by_edition = {}
    for old in existing_books:
        if old.get("edition_id"):
            old_by_edition.setdefault(old["edition_id"], old)

    # Fetch user profile and book list
    profile = get_profile()
    book_list = profile['items']
    logging.info(f"Found {configs.BLUE}{profile['total_items']} books{configs.RESET} in your account")

    # Remove some keys
    keys_to_remove = {"cover_filename", "slug", "book_id"}
    clean_books = [
        {key: value for key, value in book.items() if key not in keys_to_remove}
        for book in book_list
    ]

    # An item without an edition id cannot be fetched and is left out of the file,
    # so a record that does not match the new bookshelf is dropped instead of
    # breaking the run
    shelf_books = []
    for book in clean_books:
        edition_id = shelf_edition_id(book)
        if not edition_id:
            logging.warning(f"Skipping {book.get('title')} because the bookshelf item has no edition id")
            continue
        book["edition_id"] = edition_id
        shelf_books.append(book)

    # Books already in the file keep their data, the shelf fields are refreshed
    entries = []
    matched = set()
    to_fetch = []
    for book in shelf_books:
        old = old_by_edition.get(book['edition_id'])
        if old is not None and id(old) not in matched:
            matched.add(id(old))
            book = {**old, **book}
            if is_book_complete(old) or was_recently_fetched(old):
                entries.append(book)
                continue
        entries.append(book)
        to_fetch.append(book)

    logging.info(f"Existing database: {len(entries) - len(to_fetch)} books up to date, {len(to_fetch)} to fetch or update")
    if to_fetch:
        logging.info(f"Getting book infos.. This process can take a while")
    for book in tqdm(to_fetch, desc="Processing books", unit="book"):
        fill_book_data(book)
        # Paces the requests to keep Skoob from blocking them
        if SKOOB_REQUEST_DELAY > 0:
            time.sleep(SKOOB_REQUEST_DELAY + random.uniform(0, 0.5))

    # Keeps one record per edition and per ISBN, in the order of the bookshelf
    books = []
    seen_editions = set()
    seen_isbns = {}
    for book in entries:
        edition_id = book.get('edition_id')
        if edition_id in seen_editions:
            logging.warning(f"Skipping a duplicated edition {edition_id} of {book.get('title')}")
            continue
        seen_editions.add(edition_id)
        isbn = isbn_key(book)
        if isbn and isbn in seen_isbns:
            logging.warning(f"Book {book.get('title')} is already in the database with the ISBN {isbn}, keeping one record")
            continue
        if isbn:
            seen_isbns[isbn] = book
        books.append(book)

    # Every difference against the file loaded at the start is reported before save
    added = []
    updated = []
    removed = []
    for book in books:
        old = old_by_edition.get(book.get("edition_id"))
        if old is None:
            added.append((book.get("title"), book.get("edition_id")))
            continue
        changes = describe_book_changes(old, book)
        if changes:
            updated.append((book.get("title"), book.get("edition_id"), changes))
    new_editions = {book.get("edition_id") for book in books}
    for edition_id, old in old_by_edition.items():
        if edition_id not in new_editions:
            removed.append((old.get("title"), edition_id))

    if len(books) != profile["total_items"]:
        logging.warning(f"The account has {profile['total_items']} books, the database has {len(books)}")

    data = {
        "total_items": len(books),
        "user": {
            "email": EMAIL,
            "id": profile['user']['id'],
            "name": profile['user']['name'],
            "pagemeter": profile['user']['pagemeter'],
        },
        "books": books
    }

    logging.info(f"Data is ready")
    report_database_changes(added, updated, removed)
    is_json_complete(data)
    save_json_file(SKOOB_JSON_DATA_FILE, data=data)
    return data


# Converts timestamp to a YYYY/MM/DD date format
def convert_date(timestamp) -> str:
    if timestamp:
        return timestamp[:10].replace("-", "/")


# Gets json data and generate a csv file for goodreads
# WARNING: If file exists, it's going to be overwriten!
def build_goodreads_csv():
    skoob_data = build_skoob_json()
    books = skoob_data['books']

    logging.info(f"Generating Goodreads csv file..")

    headers = [
        "Title", "Author", "Author l-f", "Additional Authors",
        "ISBN", "ISBN13", "My Rating", "Publisher", "Binding",
        "Number of Pages", "Year Published", "Original Publication Year",
        "Date Read", "Date Added", "Bookshelves", "Bookshelves with positions",
        "Exclusive Shelf", "My Review", "Spoiler", "Private Notes",
        "Read Count", "Owned Copies"
    ]

    status_map = {
        "want_to_read": "to-read",
        "reading": "currently-reading",
        "read": "read"
    }

    goodreads_data = []
    for book in books:
        book['status'] = status_map.get(book['status'], book['status'])
        # TODO debug why it's not adding started_at to csv
        goodreads_data.append(
            {
                'Title': book.get('title', ""),
                'ISBN': book.get('ISBN', ""),
                'ISBN13': book.get('ISBN13', ""),
                'My Rating': book.get('rating', "0"),
                'Bookshelves': book.get('status', ""),
                'Exclusive Shelf': book.get('status', ""),
                'Date Read': convert_date(book.get('finished_at', "")),
                'Date Added': convert_date(book.get('started_at', "")),
            }
        )

    logging.info(f"Saving {configs.GREEN}{GOODREADS_CSV_FILE}{configs.RESET}..")
    with open(GOODREADS_CSV_FILE, mode="w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        for book in goodreads_data:
            writer.writerow(book)
    logging.info(f"File saved successfully")
    return


# --- USER INTERFACE ---
def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def main_menu():
    while True:
        clear_screen()
        print("=" * 40)
        print("       SKOOB LIBRARY EXPORTER     ")
        print("=" * 40)
        print()
        print(f" User: {configs.BLUE}{EMAIL}{configs.RESET}")
        print()
        print(" [1] Check local Skoob database")
        print(" [2] Export Skoob library")
        print(" [3] Generate Goodreads CSV file to import")
        print(" [4] Export Skoob library and generate Goodreads CSV")
        print(" [0] Exit")
        print("=" * 40)

        try:
            option = int(input("Choose an option: "))
            if option == 1:
                check_database()
            elif option == 2:
                generate_skoob_json()
            elif option == 3:
                generate_csv_goodreads()
            elif option == 4:
                export_library_and_csv()
            elif option == 0:
                print("\nExiting... See you!\n")
                break
            else:
                input("\n❌  Invalid option! Press Enter to try again...")
        except ValueError:
            input("\n⚠️   Please, enter just numbers! Press Enter...")

def check_database():
    clear_screen()
    print("--- CHECKING EXISTING DATABASE ---")
    print("")
    is_json_complete(load_json_file(filename=SKOOB_JSON_DATA_FILE))
    input("\nPress Enter to go to menu...")

def generate_skoob_json():
    clear_screen()
    print("--- EXPORTING SKOOB LIBRARY ---")
    print("")
    logging.info(f"Starting Skoob library export for user {configs.BLUE}{EMAIL}{configs.RESET}")
    build_skoob_json()
    input("\nPress Enter to go to menu...")

def generate_csv_goodreads():
    clear_screen()
    print("--- GENERATING CSV FILE TO IMPORT ---")
    print("")
    logging.info("Exporting struct data to Goodreads format...")
    build_goodreads_csv()
    input("\nPress Enter to go to menu...")

def export_library_and_csv():
    clear_screen()
    print("--- EXPORTING SKOOB LIBRARY AND GENERATING CSV FILE ---")
    print("")
    logging.info(f"Starting Skoob library export for user {configs.BLUE}{EMAIL}{configs.RESET}")
    logging.info("Exporting struct data to Goodreads format...")
    # build_goodreads_csv() builds the JSON first, so the shelf is exported only once
    build_goodreads_csv()
    input("\nPress Enter to go to menu...")

# --- MAIN FUNCTION ---
if __name__ == "__main__":
    try:
        check_config_status()
        main_menu()
    finally:
        # A packaged build keeps the console open, so a double click shows the last message
        if getattr(sys, "frozen", False):
            wait_before_closing()


# TODO
# Solve all TODOs
# Improvements
# Bugbounty and Bugfix
# Refactor the README and the installation steps
