# Reading tracker
A Python script to create Skoob JSON backup and a csv file to import in Goodreads app.

## Install

### Windows: single executable
`build-exe.ps1` packs Python, the dependencies and `env-template` into
`dist\skoob-library-exporter.exe`, a single file that runs on a computer with
nothing else installed:
```
powershell -ExecutionPolicy Bypass -File build-exe.ps1
```
The build machine needs Python 3.9+; the script creates `build\venv`, installs
`requirements.txt` and PyInstaller there and leaves
`dist\skoob-library-exporter.exe`. The first run creates `.env` next to the
executable and stops, so you fill it and run again, and the console waits for
Enter at the end so the last message stays readable. Updating means replacing
the file. The Playwright browser is not packed, so
`SKOOB_BROWSER_FALLBACK=true` needs the ZIP or the Git route below.

### Windows: MSI installer
`build-msi.ps1` wraps `dist\skoob-library-exporter.exe` in a per-user MSI,
building the executable first when it is missing. It needs the WiX toolset:
```
dotnet tool install --global wix --version 5.*
powershell -ExecutionPolicy Bypass -File build-msi.ps1
```
It writes `dist\SkoobLibraryExporter-<version>-x64.msi` (`-Version 1.2.3`
changes the version, default `1.0.0`). Installing it needs no administrator: the
executable goes to `%LOCALAPPDATA%\Programs\SkoobLibraryExporter`, and the Start
Menu and the Desktop get a "Skoob Library Exporter" shortcut.

### Windows: from the ZIP
No Git is needed on Windows: choose **Code → Download ZIP** on GitHub, extract
the folder somewhere you can keep (the exporter writes its files there) and run
the script from inside it:
```
powershell -ExecutionPolicy Bypass -File install-windows.ps1
```
Right-clicking the file and choosing **Run with PowerShell** does the same. The
script starts by checking for Python 3.9+ and installs it with winget when it is
missing, then creates the `skoob_export` virtual environment in the folder,
copies `env-template` to `.env`, installs `requirements.txt`, opens the `.env`
for you and starts the exporter. Running it again from a new ZIP reuses the
existing virtual environment and never overwrites an existing `.env`.

### Linux
Git and Python 3.9+ are required. The script clones the project into
`$HOME/reading-tracker` (or pulls the clone that is already there), installs
the dependencies and starts the exporter:
```
bash install-linux.sh                            # $HOME/reading-tracker
bash install-linux.sh ~/tools/reading-tracker    # another folder
```
It does not run `sudo`: when Python 3.9+, `python3-venv` or Git is missing it
prints the command to run and stops. An existing `.env` is never overwritten.

Manual installation:
```
git clone https://github.com/rhobernardi/reading-tracker.git
cd reading-tracker
python3 -m venv skoob_export
source skoob_export/bin/activate      # Windows: skoob_export\Scripts\Activate.ps1
pip install -r requirements.txt
cp env-template .env                  # Windows: copy env-template .env
python3 skoob_exporter.py
```

The scripts do not download the browser. It is only needed for
`SKOOB_BROWSER_FALLBACK=true`:
```
python3 -m playwright install chromium
```

ISBN-10 and ISBN-13 come from the book API, which is not behind Cloudflare.
Some editions have no ISBN registered on Skoob: those books are listed at the
end of the run with an empty ISBN, and the Chromium window (Playwright) is only
used for them when `SKOOB_BROWSER_FALLBACK=true`. The book pages are behind
Cloudflare, so that fallback needs a visible window: run with
`SKOOB_HEADLESS=false` and solve the challenge by hand.

`TOKEN_CLIENT` or `EMAIL` + `PASSWORD` is mandatory. When `TOKEN_CLIENT` is
missing or expired the script logs in with `EMAIL` + `PASSWORD` against
`/api/v1/user/signin-by-password` (not behind Cloudflare) and writes the returned
token to `.env`. If that is not possible it logs a `critical` error saying which
of the two to fill in `.env` and exits with code 1. Only the expiration date is
logged, never the token itself.

The login is not done in a browser window: the Skoob pages are behind Cloudflare
and a window driven by Playwright cannot pass the challenge. To fill
`TOKEN_CLIENT` by hand, log in to Skoob in your own browser, open DevTools →
Network, pick any request to `prd-api.skoob.com.br` and copy the `Authorization`
header (the JWT). The password stays in plain text in the gitignored `.env`:
pasting the token and leaving `PASSWORD` out is the safer option. Accounts that
log in only by the e-mail code have no password to give, so they must paste
`TOKEN_CLIENT`.

`USERID` and `SKOOB_USERNAME` are read from the logged in profile
(`GET /api/v1/user/me`) on every run and written to `.env`, so a wrong value
there is corrected. The output files are named after both:
`out/skoob-data-<userid>-<username>.json` and
`out/goodreads-library-<userid>-<username>.csv`, with the username lowercased
and without accents. `SKOOB_USERNAME` is not called `USERNAME` on purpose: on
Windows that variable already exists and `python-dotenv` does not overwrite it.

Optional settings:
- `PASSWORD` - Skoob password, used to log in and get a token when the one in
  `.env` is missing or expired (default: not set, the browser is used instead).
- `SKOOB_REQUEST_DELAY` - seconds slept between books (default `2`), used to
  keep Skoob from blocking the requests.
- `SKOOB_RETRY_INCOMPLETE_DAYS` - days before a book the API says has no ISBN
  is searched again (default `7`; `0` searches it on every run). The date of
  the last successful search is kept in the record as `last_fetched_at`.
- `SKOOB_BROWSER_FALLBACK` - `true` reads the book page in a browser when the
  API has no ISBN for that book (default `false`).
- `SKOOB_HEADLESS` - `false` shows the browser window (default `true`).

## Run the scraper
```
python3 skoob_exporter.py
```

Generating the database again updates the existing JSON instead of starting over:
books that already have their ISBN and reading data are kept without any request,
only the new or incomplete ones are fetched, and books no longer in the account
are dropped. A book the API says has no ISBN stays incomplete, but it is not
searched again until `SKOOB_RETRY_INCOMPLETE_DAYS` has passed since the last
search; a new edition of that book on the shelf comes as a new record and is
fetched right away. Delete `out/skoob-data-*.json` to force a full download.

## TODO
- Solve all TODOs
- Improvements
- Bugbounty and Bugfix
- Refactor the README and the installation steps
