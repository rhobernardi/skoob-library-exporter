# AGENTS.md

Instructions and context for AI agents (Freebuff, Codebuff, Claude, Copilot, Cursor, etc.) working in this repository.

---

## 1. Project context

### What it is

`skoob-exporter` is a Python program that serves a local web page and exports a **Skoob** bookshelf to:

1. A **JSON** backup (`out/skoob-data-<USERID>.json`);
2. A **CSV in the Goodreads import format** (`out/goodreads-library-<USERID>.csv`).

It is not a hosted web service: the page lives on loopback and only while the program runs. It has no database of its own and no build step. The JSON file in `out/` is the only persistence.

### Stack
- **Python 3** (f-strings and `datetime.timezone`, so 3.9+ in practice).
- No framework, no project manager, no automated tests, no CI.
- Dependencies pinned in `requirements.txt`: `requests`, `PyJWT`, `python-dotenv`, `tqdm`, `urllib3`, `certifi`, `charset-normalizer`, `idna`, `colorama`.
- Setup: `python3 -m venv skoob-library-exporter` → `source bin/activate` → `pip install -r requirements.txt`.

### File layout
| File | Role |
|---|---|
| `skoob_exporter.py` | The engine: config checks, login, Skoob scraping, JSON and CSV generation, and the console flow (`--terminal`). It is also the entry point: without arguments it starts the local site. |
| `server/app.py` | The local web server, standard library only: serves the `web/` folder and the JSON API the page calls, running the engine work in threads. It receives the engine module in `run_server()` instead of importing it, so the program never holds two copies of its globals. |
| `web/` | The front: `index.html`, `app.js`, `styles.css` and `i18n.js`. No framework and no build step, so the packaged executable only ships these files. |
| `configs.py` | Only `logging` configuration and ANSI color codes (`RESET`, `RED`, `GREEN`, `YELLOW`, `BLUE`, `GRAY`). |
| `texts.py` | Every text the user reads, in `en` and `pt`, plus `LANG`, `t()` and `set_language()`, and the bilingual labels of the language screen. Portuguese is listed first and `LANG` starts as `pt`, so an empty answer on the screen keeps it. Data only: it imports nothing from the program. |
| `requirements.txt` | Pinned dependencies. |
| `env-template` | Model for the environment variables, copied to `.env`. |
| `install-windows.ps1` | Windows installer for the ZIP download flow: runs from `$PSScriptRoot`, unblocks itself from the browser mark, installs Python 3.9+ with winget (or opens the python.org page) when it is missing, creates the `skoob_export` venv, copies `env-template` to `.env`, installs `requirements.txt`, opens `.env` and runs `skoob_exporter.py`. |
| `install-linux.sh` | Linux installer (`bash install-linux.sh [folder]`, default `$HOME/skoob-library-exporter`): checks Python 3.9+ and Git, clones or pulls the project, creates the `skoob_export` venv, copies `env-template` to `.env`, installs `requirements.txt`, opens `.env` and runs `skoob_exporter.py`. It does not run `sudo`, it only prints the `apt`/`dnf`/`pacman`/`zypper` command when Python, `python3-venv` or Git is missing. |
| `build-exe.ps1` | Builds `dist\skoob-library-exporter.exe` with PyInstaller: creates `build\venv`, installs `requirements.txt` plus PyInstaller there, and packs `env-template` into the unpacked root and the `web/` folder into an unpacked `web/` folder with `--add-data` (the destination is a folder name: PyInstaller copies the content of the source folder into it), excluding the unused optional packages (`playwright`, `greenlet`, `pyee`). PyInstaller does not cross-compile, so the executable is built on Windows only. |
| `build-linux.sh` | Same build as `build-exe.ps1` for Linux: `bash build-linux.sh` creates `build/venv`, installs `requirements.txt` plus PyInstaller there and writes `dist/skoob-library-exporter`, an ELF file, with the same `--add-data` of `env-template` (unpacked root) and `web/` (unpacked `web/` folder) and the same exclusions (`playwright`, `greenlet`, `pyee`). The only difference is the `:` separator of `--add-data`, which POSIX needs instead of the `;` used on Windows. PyInstaller does not cross-compile, so this builds on Linux only. |
| `.gitignore` | Standard Python template; ignores `.env`, `out/` and `dist/`. |
| `README.md` | Short index in Brazilian Portuguese: what the program is, what it is not, links to the three documents and the planned improvements. `docs/README.en-US.md` is its English mirror. |
| `docs/installation.{pt-BR,en-US}.md` | Single installation guide, **Windows first and then Linux**, ending with the program on the menu and pointing to the usage guide. The `Fill in the .env` section is shared by both systems, and `install-linux.sh` is the only alternative flow at the end: the ZIP / `install-windows.ps1` path is no longer documented. |
| `docs/usage.{pt-BR,en-US}.md` | Single usage guide for both systems: menu options, the first export step by step, the output files, credentials and password, language, the `.env` table and the common problems. |
| `docs/disclaimer.{pt-BR,en-US}.md` | The full statement of what the project is and is not, the endpoints it calls, what happens to credentials and data, and the known limits. |
| `docs/images/` | Screenshot placeholders per system and language (`windows` or `linux` / `pt-BR` or `en-US`). The guides reference the prints in commented blocks until the images exist. |

### Environment variables (`.env`, loaded with `python-dotenv`)
| Variable | Where it comes from | Required |
|---|---|---|
| `EMAIL` | Skoob account e-mail | yes |
| `USERID` | profile code, taken from the Skoob profile URL; read from `/api/v1/user/me` on every run and written back to `.env` | no, the API fills it |
| `SKOOB_USERNAME` | Skoob user name, read from `/api/v1/user/me` on every run and written back to `.env`; not called `USERNAME` because Windows already defines that variable and `load_dotenv()` does not overwrite it | no, the API fills it |
| `TOKEN_CLIENT` | **JWT** copied from the request headers of an authenticated browser session; written back to `.env` after a password login | yes, unless `EMAIL` + `PASSWORD` can log in |
| `PASSWORD` | Skoob account password, used for the password login (`/api/v1/user/signin-by-password`); optional, and the only way the password reaches the disk | no, the terminal asks for it |
| `SKOOB_REQUEST_DELAY` | seconds slept between books, to keep Skoob from blocking the requests (default `2`) | no |
| `SKOOB_RETRY_INCOMPLETE_DAYS` | days before an ISBN-less book is searched again (default `7`, `0` disables the wait) | no |
| `SKOOB_CHECKPOINT_EVERY` | books between JSON checkpoints in the shelf loop (default `10`, `0` disables). Each checkpoint writes every shelf record known so far, so the ones not fetched yet stay incomplete and are fetched next run | no |
| `LANGUAGE` | remembered choice of the language screen, `en` or `pt`; `normalize_language()` also accepts `pt-BR`, `pt_BR`, `en-US` and similar prefixes. Empty or unknown shows the screen and the answer is written back with `save_env_value()` | no, the screen fills it |

`check_config_status()` runs first: it creates `out/` if missing, and when `TOKEN_CLIENT` is missing or expired it tries `login_with_password()` (only when `EMAIL` and `PASSWORD` are set: one `POST /api/v1/user/signin-by-password`, no retry, 404 means unknown e-mail, 401 means wrong password). If that does not return a token, `choose_login_method()` asks whether the login uses the account password (`[1]`) or another method (`[2]`, an existing `tokenClient`); `[2]` calls `ask_token_client()`, which prints `print_token_instructions()`, opens `SKOOB_LOGIN_URL` through `webbrowser.open()` in the browser the user already has, and waits for the token: on Windows `wait_for_clipboard_token()` polls the clipboard through `read_clipboard_text()` (`ctypes`, so no extra dependency) every `CLIPBOARD_POLL_SECONDS` for up to `CLIPBOARD_WAIT_SECONDS` and accepts the value as soon as a copied `Cookie`/`tokenClient` shows up — Enter in that wait goes back to the paste, and an expired token is announced once — while on every other system, or when the wait finds nothing, the value is pasted in the prompt: `extract_token_client()` keeps only the token when a whole `Cookie` header (or a `tokenClient=...` piece) is pasted, `valid_token_client()` accepts it, and the token reaches `.env` through the `save_token_client()` call below; an empty answer, or `AUTH_INPUT_ATTEMPTS` invalid ones, exits with code 0 so the user pastes `TOKEN_CLIENT` into `.env` by hand. Nothing is read from the browser: no cookies, no page driving — the clipboard only holds what the user copied. With `[1]`, `login_from_prompt()` asks for the credentials in the terminal: `ask_email()` (Enter keeps `EMAIL`) and `ask_password()`, which echoes one `*` per character through `msvcrt` on Windows and `termios` on POSIX and falls back to `getpass` when stdin is not a terminal, up to `AUTH_INPUT_ATTEMPTS` tries. The e-mail typed is saved with `save_env_value("EMAIL", ...)` and **the password is only handed to `login_with_password(email, password)` and never written to disk**. A password written in `.env` is used by the same call and then removed: `clear_saved_password()` rewrites `PASSWORD=` empty once `login_with_password()` returns a token, so the guides promise exactly that and the password does not stay on disk. When nothing works, `login_required()` logs `critical` lines saying that `EMAIL` (terminal login) or `TOKEN_CLIENT` are the way in — and how to copy the JWT from DevTools — then exits with code 1. **There is no login through the website**: the password endpoint above is the only automatic way to get a token. The token returned by the password login is written to `.env` by `save_token_client()`, which rewrites only that line, and kept in memory. `valid_token_client()` only decodes the JWT with `verify_signature=False` and checks the `exp` claim through `token_expiration()`; a token valid on paper may still be rejected by the server — the code comment says so explicitly. Only the expiration date is logged, never the token. Every run then calls `get_profile_from_api()`, which reads `GET /api/v1/user/me` with the token and takes `USERID` from `id`, `user_id`, `userId` or `_id` and `SKOOB_USERNAME` from `username`, `nickname`, `user_name` or `slug` (also nested under `user` or `data`). The API value wins over the one in `.env` — a mismatch logs a warning — and both are saved back with `save_env_value()`. `refresh_output_files()` then rebuilds the output file names, which are computed at import time from `USERID`: `skoob-data-{USERID}-{username}.json`, with the username through `safe_filename_part()` (lowercase, accents removed, anything outside `[a-z0-9._-]` turned into `-`) and left out when the API does not return it.

### Execution flow
`python3 skoob_exporter.py` → `run_web()` → `run_server()` from `server/app.py`, which serves the page on a free loopback port, prints the URL and opens it with `webbrowser.open_new_tab()` in the default browser of the system. The `--terminal` argument goes to `run_terminal()` and to the flow below.

`python3 skoob_exporter.py --terminal` → `ensure_language()` (a valid `LANGUAGE` in `.env` is applied through `set_language()` and the screen is skipped; an empty or unknown value shows the language screen, stores the answer in `LANG` and writes it to `LANGUAGE`) → `check_config_status()` (which asks the credentials and prints the privacy notice when no token works) → `main_menu()` (loop with `clear_screen()` and `input()`):

- `[1] Check local Skoob database` → `check_database()` → `plan_database()` (the shelf matching the export uses, with no per-book request) and `is_json_complete()` over the shelf as it is now, so it logs the same `books_found`/`database_state` lines as the export and lists the books without ISBN. It writes nothing.
- `[2] Export Skoob library` → `generate_skoob_json()` → `build_skoob_json()`.
- `[3] Generate Goodreads CSV file to import` → `generate_csv_goodreads()` → `build_goodreads_csv()`.
- `[4] Export Skoob library and generate Goodreads CSV` → `export_library_and_csv()` → `build_goodreads_csv()`, which builds the JSON first so the shelf is fetched once.
- `[0] Exit`.

### Local web front
`server/app.py` is the local site and the `web/` folder is the front; the engine stays in `skoob_exporter.py`.
- `run_server(engine, open_browser=True)` binds a `ThreadingHTTPServer` to `127.0.0.1:0` — a free loopback port, unreachable from another machine — prints the URL with `t("web.serving")` and opens it with `webbrowser.open_new_tab()`. When the browser cannot be opened the URL is printed with `t("web.no_browser")`.
- Routes: the page (`/` plus `app.js`, `i18n.js`, `styles.css`); `GET /api/state` (language, platform, token presence), `/api/session` (user, token expiration, output files), `/api/job`, `/api/clipboard`; `POST /api/language`, `/api/login/password`, `/api/login/token`, `/api/clipboard/start`, `/api/export` (`check`, `json`, `csv`, `both`) and `/api/shutdown`; `GET /api/download/json` and `/api/download/csv`.
- `App` holds the session, the job and the clipboard watch. Exports run in a thread and the engine reports progress through the optional `progress` argument of `build_skoob_json()` and `build_goodreads_csv()`; the console passes nothing, so the CLI is unchanged.
- The password typed on the page goes straight from the server to `/api/v1/user/signin-by-password` and is never stored; the token is saved by the same `save_token_client()`/`save_env_value()` calls the console uses, and `clear_saved_password()` still empties a `PASSWORD` that was in `.env`.
- The page can never capture the `tokenClient` by itself: the cookie belongs to `skoob.com.br` and the page runs on `127.0.0.1`. The copy is always made by the user (pasted in the box, through `navigator.clipboard`, or by the Windows clipboard watch that `read_clipboard_text()` already does). No document may promise an automatic capture on the redirect.
- A POST whose `Origin` is not the server itself is refused with 403, every response is `no-store`, and the JSON bodies are capped at `MAX_REQUEST_BYTES`.
- The login card has two tabs: `E-mail e senha` (`login.tabPassword`, the password form) and `Outro método` (`login.tabToken`, the guide sentence, the Skoob button, the paste button and the Cookie box). `showTab()` in `web/app.js` shows only the chosen panel. A new text goes to `web/i18n.js` in both languages.
- After the login the page shows two buttons only: `Verificar dados exportados` (`check`) and `Exportar e gerar CSV` (`both`). `POST /api/export` still accepts `json` and `csv`, but no button sends them. The progress bar of a finished check stays at 100% with no text and no animation.
- The page is one column at 640 px and below; the title uses `clamp()`, so it grows with the window without a media query.
- `POST /api/shutdown` sets `engine.CLOSED_FROM_PAGE`, so a packaged build closes the console at once after `Sair`; any other end of the run still waits for a key in `wait_before_closing()`. The page also calls `window.close()` after the shutdown; a browser may refuse to close a tab it did not open from a link, so the footer then says the program has closed.
- `web/app.js` re-reads `/api/session` every `FILES_REFRESH_MS` (10 s) while the page is open, so the `out/` list follows a file that the export keeps rewriting through its checkpoints. The timer stops when the server answers `network`.

### Endpoints and scraping
- Full bookshelf: `GET https://prd-api.skoob.com.br/api/v1/bookshelf` with `limit=15000` (single page), `bookshelf_type=book`, `user_id=USERID`, `filter=all`, `search_type=title`.
- Book options: `GET https://prd-api.skoob.com.br/api/v1/book/{edition_id}/options` (returns `reading_goal_year`, `format`, `reading_dates`).
- Logged in user: `GET https://prd-api.skoob.com.br/api/v1/user/me` with the token in `Authorization` returns the profile, including the user code used as `USERID`.
- Login: `POST https://prd-api.skoob.com.br/api/v1/user/signin-by-password` with `{"email", "password"}` and headers `platform-origin-login: web` plus `Content-Type: application/json` returns `{"token"}` (JWT, ~30 days, the same value the web app stores in the `tokenClient` cookie). It is not behind Cloudflare and has no captcha; 401 is a wrong password, 404 is an unknown e-mail. The web app's passwordless path is `POST /api/v2/user/request-token` with `{"email"}`, which only sends a code by e-mail and therefore cannot be automated.
- ISBN: `GET https://prd-api.skoob.com.br/api/v1/book/{edition_id}` returns `isbn10` and `isbn13` and is **not** behind Cloudflare. The book page (`https://www.skoob.com.br/pt/book/{edition_id}`, regex `ISBN-\d+:\s*([\w]+)`) is behind Cloudflare and is **not** read by the program: the ISBN comes from the API above only.
- `request_url()` centralizes headers (Chrome `User-Agent`, `Authorization: TOKEN_CLIENT`, Skoob `Origin`/`Referer`, `Accept-Language: pt-BR`) and handles `Timeout`/`HTTPError` through `logging`. 200s timeout. `retries=N` retries `403/429/5xx` and timeouts after the `SKOOB_RETRY_DELAYS` backoff (15/30/60/120/300s).
- The book loop uses `tqdm` and sleeps `SKOOB_REQUEST_DELAY` (plus jitter) after each book. A commented debug counter stops after 5 books.

### Important behaviors (easy to break)
- `build_skoob_json()` **updates** an existing JSON instead of rebuilding it: it always reads the bookshelf (one request), keeps the per-book data of records that `is_book_complete()` accepts, and calls `fill_book_data()` only for the missing ones. Delete the file to force a fresh scrape.
- `build_goodreads_csv()` **always overwrites** the CSV and depends on the already-built JSON.
- `is_json_complete()` only warns (log + print) about books without ISBN/ISBN13; it returns `False` but raises nothing. It reads the ISBNs through `isbn_key()`, so a record that was never fetched (no ISBN keys) is reported as incomplete instead of raising `KeyError`.
- `build_skoob_json()` ends by comparing the final list with the file loaded at the start and printing every change: `added`, `updated` (field by field, `old -> new`) and `removed`, through `report_database_changes()`. `describe_book_changes()` ignores `last_fetched_at` (it changes on every refetch); with no difference the run says the database already matches the shelf. A shelf edit such as `status` moving to `reading` must therefore always show up there.
- `build_skoob_json()` mutates each book dict (`book['ISBN']`, `book['status']`, etc.) — the saved JSON is that same mutated object.
- The CSV fills only a subset of the Goodreads header columns; the rest stay empty. Status mapping: `want_to_read→to-read`, `reading→currently-reading`, `read→read`.
- `convert_date()` takes an ISO timestamp and returns `YYYY/MM/DD`, returning `None` when empty.
- `save_json_file()` writes with `indent=4` and `ensure_ascii=False`, through `<file>.tmp` plus `os.replace()`, so an interrupted write never leaves a truncated JSON (a broken file makes `load_json_file()` exit). Every write creates the folder of the output file first, through `ensure_folder()`: the page never passes by `check_config_status()`, so the first checkpoint of a web run could reach a missing `out/`. `ensure_folder()` only creates, it never deletes or truncates what is already there.
- `build_skoob_json()` saves a checkpoint every `SKOOB_CHECKPOINT_EVERY` books and once more inside `except BaseException` before re-raising, so a network failure, a bug or Ctrl+C keeps everything fetched so far. `deduplicate_books()` and `database_dict()` are shared by the checkpoints and the final save, so both write the same shape. Both checkpoints save with `quiet=True`, so no log line cuts the progress bar; a failed checkpoint still warns through `log.checkpoint_error`. Only the final save writes `log.saving_file` and `log.file_saved`.
- The output file names are built at import time and rebuilt by `refresh_output_files()` after the profile is read; a `USERID` change at runtime without that refresh would leave the names pointing at the old user.
- A record is matched to the shelf by `edition_id`, and after the fetch the list is deduplicated by `isbn_key()` (ISBN13, else ISBN10), so a book whose edition changed on the website updates the existing record instead of adding a second one. `total_items` is written as `len(books)`, which keeps it equal to the number of records in the file.
- `clear_saved_password()` only runs after `login_with_password()` returned a token, and only touches a `PASSWORD` that came from the env file; the terminal prompt never writes a password, so the next run asks for the password again in the terminal when the token expires.
- `is_book_complete()` requires an ISBN and the `reading_goal_year`, `format` and `reading_dates` keys, so a book without ISBN stays incomplete. `was_recently_fetched()` then skips the fetch while `last_fetched_at` is inside `SKOOB_RETRY_INCOMPLETE_DAYS`, and `fill_book_data()` only writes that date when both requests answered — a failed request is retried on the next run.
- `load_json_file()` logs `critical` and exits with code 1 when the JSON cannot be parsed, so a corrupt database is never overwritten by a fresh scrape.
- `shelf_edition_id()` reads the edition from `edition_id` or from a nested `edition`; a bookshelf item without any of them is skipped with a warning and left out of the file, and records that do not match the new bookshelf are dropped, so the JSON stays a mirror of the shelf.
- `fill_book_data()` only writes a field when the request answered: `get_isbn()` returns `None` when the ISBN API could not be read, so a known ISBN is not erased, and `get_book_infos()` returns `{}` on failure, which leaves the record incomplete for the next run instead of freezing `None` as an answer.
- `get_isbn_from_api()` returns `None` when the API could not be read and `{}` when the API answered without ISBN. Do not merge the two: only the second means the book has no ISBN on Skoob.
- `get_book_infos()` returns `{}` when the options request fails, so the loop uses `.get()` for `reading_goal_year`, `format` and `reading_dates`.
- Books without ISBN are not an error: the run finishes and `is_json_complete()` lists them at the end.
- A packaged build (`sys.frozen`) changes to its own folder first and, on the first run, writes `.env` from the bundled `env-template` **without exiting**, so `.env` and `out/` always sit next to `skoob-library-exporter.exe` no matter where the shortcut starts it. After the language screen, `choose_login_method()` asks how to sign in: `[1]` goes on to the terminal password login, and `[2]` (another method, with the `tokenClient`) calls `ask_token_client()`: it prints the guide URL (`auth.token_docs_url`) and the path of the `.env`, opens `SKOOB_LOGIN_URL` with `webbrowser.open()` and accepts the token — on Windows the whole copied `Cookie` is caught from the clipboard by itself, otherwise the value is pasted (the bare token or the whole `Cookie` header) — which is saved in `.env` before the menu opens; pressing Enter skips the paste, and then it exits with code 0 so the user pastes `TOKEN_CLIENT` into the file and runs the program again.

### Code conventions
- **Everything is written in English**: code, comments, log messages, CLI text and documentation. See rule 2.4.
- Every text the user reads goes through `t("key", **kwargs)`, defined in `texts.py` with one `en` and one `pt` entry per key; a missing `pt` key falls back to English. New user-facing text means a new key in both languages, never a literal string in `skoob_exporter.py`.
- The web front keeps its own texts in `web/i18n.js` (`en` and `pt`, same keys), and `server/app.py` answers with machine codes (`invalid_token`, `busy`, ...) that the page translates: the server carries no user text. Console messages of the server itself still use `t()`.
- Log colors come from `configs.py`, interpolated with `{configs.COLOR}...{configs.RESET}`.
- The menu UI uses `print` + `input` with emojis (`❌`, `⚠️`) and `"=" * 40` section rules.
- Small functions, each preceded by a one-line `#` comment stating its purpose; sections separated by `# --- CONSTANTS ---`, `# --- FUNCTIONS ---`, `# --- USER INTERFACE ---`, `# --- MAIN FUNCTION ---`.
- Occasional type hints (`-> bool`, `-> json`), double quotes, 4-space indentation.

### Known issues / backlog
- The TODO list lives at the end of `skoob_exporter.py` only: solve all TODOs, improvements, bugfixes, and refactor the README and the installation steps (`python3 -m venv skoob-library-exporter` inside the cloned folder, the `.env` copy). `README.md` no longer carries a roadmap/TODO section.
- TODO in code: refactor the README and the installation steps, check JWT validity before start (partially done), sync an existing JSON with the site, `started_at` is not being written to the CSV.
- Passwordless login is the planned replacement for the terminal password: Skoob sends a login link by e-mail, and the request behind that link has to be captured in a browser before it can be automated. The other ideas (OS keyring, early token renewal, `--dry-run`) are listed in the READMEs' "Planned improvements" section.
- There is no linter or CI: anything touching the real endpoints has to be validated with `python3 skoob_exporter.py` and a valid `.env`.
- The user's e-mail is written into the output JSON — be careful when sharing that file.

### What touches a browser
- **The program does not log in through the website.** Authentication goes through the password endpoint and every piece of Skoob data comes from the API. The browser is used in two places only: `webbrowser.open_new_tab()` opens the local site in `server/app.py`, and `webbrowser.open(SKOOB_LOGIN_URL)` inside `ask_token_client()` opens the Skoob login page in the console flow so the user can copy the `tokenClient` themselves. Neither reads cookies nor drives a page — the Windows clipboard reader only sees the copy the user made — so no document may claim the program logs in through the website.
- The `SKOOB_BROWSER_FALLBACK` / `SKOOB_HEADLESS` flags and the Playwright code that still exist in `skoob_exporter.py` are leftovers from the browser experiment. They are disabled, unused by the local site, unused for authentication and unused for any Skoob interaction: do not build features on top of them and do not document them to users.
- The frontend decision is made: it is the local site in `web/`, served by `server/app.py` and opened in the browser the user already has. No bundled browser ships with the project.

---

## 2. Rules for AI agents

### 2.1 Commits and push only on `ai-dev`
- AI agents may **only commit and push on the `ai-dev` branch**.
- Never commit or push on `main`, `development`, `freebuff/*` or any other branch.
- If `ai-dev` does not exist, create it from `main` (`git checkout -b ai-dev`) before committing.
- Never `git push --force`, and never rewrite history (`rebase`, `reset --hard`) on remote branches.
- Code edits themselves may be made on the current working branch; commits and pushes are restricted to `ai-dev`.

### 2.2 Two-step confirmation (required on every prompt)
1. **Before changing anything**, state exactly what will change: files, functions and the expected effect on behavior. Be specific, not generic.
2. **Wait for the user's confirmation.** Do not edit anything until there is an explicit confirmation.
3. If the user wants to change the plan, ask for an opinion or propose a different idea, discuss/adjust the plan and **wait for a new confirmation** before applying.
4. Only after that confirmation, **apply the changes**.
5. Once applied, **stop and present the result** (diff/summary of what changed, files touched, how to validate). Do not commit and do not push at this point.
6. **Wait for the user to review the code and give a second confirmation.** Only then commit and push — and only on the `ai-dev` branch, as per 2.1.

Cycle summary: **announce → confirm → apply → review → confirm again → commit/push on `ai-dev`**.

### 2.3 Secrets and sensitive data
- Never commit `.env`, and never write real `TOKEN_CLIENT`, `EMAIL` or `USERID` values into code, logs, tests, messages or chat.
- Always use `env-template` as the reference for variable names.
- Files generated in `out/` contain the user's e-mail and personal reading data: do not commit them and do not paste them into conversations.

### 2.4 Language
- **All code must be written in English**: identifiers, comments, docstrings, log messages, CLI/menu text and commit messages.
- Documentation is bilingual: `README.md` and the `docs/*.pt-BR.md` files are written in Brazilian Portuguese, and `docs/README.en-US.md` plus the `docs/*.en-US.md` files are their English versions. See rule 2.5.
- Portuguese is only acceptable in conversation with the project owner or in the `pt-BR` documentation files listed above, never anywhere else in the repository.
- Existing Portuguese content outside those `pt-BR` files should be translated when it is touched, unless a task explicitly says otherwise.

### 2.5 Keep the English version in sync with the Portuguese one
Every document exists in two versions:

| Portuguese | English |
|---|---|
| `README.md` | `docs/README.en-US.md` |
| `docs/installation.pt-BR.md` | `docs/installation.en-US.md` |
| `docs/usage.pt-BR.md` | `docs/usage.en-US.md` |
| `docs/disclaimer.pt-BR.md` | `docs/disclaimer.en-US.md` |

- **Every time `README.md` or any `*.pt-BR.md` document is changed, update its English counterpart in the same change.** A Portuguese edit without the matching English edit is an unfinished change, never a complete one.
- The two versions must describe the same thing: same sections in the same order, same tables, same commands, same file names, same links and the same amount of detail, differing only in the language. Adapt idioms instead of translating word by word.
- Sections and features added to one version must be added to the other, and sections removed from one must be removed from the other. `README.md` intentionally has no roadmap/TODO section, so neither does the English version.
- After editing, check both files: they must have the same headings in the same order, and every relative link must point to a file that exists in both of them.
- If the English update really cannot be done (unknown term, missing information), say so explicitly in the reply and leave a note so the divergence is not forgotten.
