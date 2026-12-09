# How to use

This guide starts with the program installed and the `.env` filled in. If you have not got there yet, do the [installation](installation.en-US.md) first.

[Versão em português](usage.pt-BR.md) · [README](../README.md)

---

## Opening the program

- **Windows:** double-click `skoob-library-exporter.exe`, in the folder where you put it.
- **Linux:** in the terminal, enter the project folder, activate the virtual environment and run:

```
cd ~/skoob-library-exporter
source skoob_export/bin/activate
python3 skoob_exporter.py
```

If you would rather not activate the environment, call its Python directly: `./skoob_export/bin/python skoob_exporter.py`.

The program starts a local site and opens a new tab in your default browser. The first time the page asks for the login (the [installation](installation.en-US.md#3-first-run-the-env-and-the-login) shows the two paths); after that, with the login done, it shows the buttons:

- **Check exported data**
- **Export and generate CSV**

Click the button of the action you want and follow the progress bar. To close everything, use **Close**, in the footer of the page. After the login the footer also shows **Sign out**, which deletes the saved token and goes back to the login screen. The console window has to stay open, because it is the server of the site. Whoever prefers the old console menu runs `python3 skoob_exporter.py --terminal`.

## What each option does

- **Check exported data** (option `1` in the terminal, where it appears as *Check local database*) — compares the JSON you already have with the Skoob shelf and shows how many books are up to date, how many will be fetched and how many have no ISBN. It **writes nothing** and downloads no book: it is only a check, useful to know how long the export will take.
- **Export Skoob library (JSON)** (option `2`) — exports your shelf to the JSON.
- **Generate Goodreads CSV** (option `3`) — builds the CSV from the JSON already exported.
- **Export and generate CSV** (option `4`) — does both at once. **This is the recommended action on the first run.**
- **Close** (option `0` in the terminal) — closes the site and the program, and tries to close the browser tab.

## First export, step by step

1. Open the program, as shown above, and sign in on the page.
2. Click **Export and generate CSV**.
3. The page shows a progress bar while it fetches each book of your shelf, one by one. It waits about 2 seconds between books so Skoob is not overloaded, so a large shelf can take a few minutes. Leave the page and the console window open until it finishes.
4. At the end the page says it is finished and the console lists what changed compared with the previous backup (books added, updated and removed), warning when a book was left without an ISBN.
5. The files show up in the **Generated files:** list, each one with its **Download** button; they live in the `out/` folder — see the next section.

> 📷 **Image:** save the screenshot at `docs/images/windows/en-US/09-exportando.png`
> <!-- ![Export progress bar](images/windows/en-US/09-exportando.png) -->

## Where the files are

Both files are created in the `out/` folder, inside the program folder:

- **Windows:** `<folder of the .exe>\out\`
- **Linux:** `~/skoob-library-exporter/out/`

| File | What it is for |
|---|---|
| `skoob-data-<userid>-<username>.json` | your backup: reading status, dates, format and ISBN of each book |
| `goodreads-library-<userid>-<username>.csv` | your library ready to import into Goodreads |

The `.csv` is the file you import into Goodreads, under **My Books → Import and export**. The `.json` is the backup: keep it and use it for the next updates.

To open the folder quickly: on Windows, **Win + R** and paste the executable folder path followed by `\out`; on Linux, `ls -lh out/` lists the files.

> 📷 **Image:** save the screenshot at `docs/images/windows/en-US/11-pasta-out.png`
> <!-- ![The out folder with the files](images/windows/en-US/11-pasta-out.png) -->

## On the next runs

Running the program again **does not download everything twice**. The JSON is updated: books that are already complete are kept without any request, and only new and incomplete ones are fetched. The CSV is always built from the JSON.

- The JSON is written to disk every 10 books (`SKOOB_CHECKPOINT_EVERY`) and also when the run is interrupted by a network error, Ctrl+C or any failure: whatever was already fetched is kept, and the next run continues from there. These writes print nothing, so the progress bar is not broken; a failed write shows a warning.
- The write is atomic (a temporary file is swapped in at the end), so an interruption in the middle of a write does not corrupt the file.
- To force a fresh download, delete `out/skoob-data-*.json` and export again.

## Password and credentials

Your credentials stay **only on your machine**, in the `.env` file, in plain text, next to the program (or the executable, on Windows).

- The `.env` **is sent nowhere**: the program has no server, no telemetry and does not send your data to third parties.
- The e-mail and password are used in a single place: the login request to Skoob itself, which returns an access token. That token is what the program uses to read your shelf.
- The `.env` is in the project `.gitignore`, so it never goes to Git.
- **The password does not have to be in the file.** When there is no valid token, the page asks for the e-mail and the password in the form (in the console menu the password is typed with one `*` per character). What you type exists only in memory, during the request: nothing is written. The file keeps the e-mail and the token.
- If you write `PASSWORD` in the `.env` yourself, then the password goes to disk in plain text — it is the only path where it reaches the file — and the program empties that line as soon as the login returns a token.
- If you are not comfortable even typing the password, use the alternative `TOKEN_CLIENT`: you sign in on the website yourself and paste the token of your browser session. The step-by-step instructions are in the [installation](installation.en-US.md#fill-in-the-env).
- The token expires (about 30 days). When that happens, the program uses the `PASSWORD` from the file if you filled that line in again; otherwise it asks for the password on the page (or in the terminal, with `--terminal`) and writes the new token.

The JSON files in `out/` contain your ID, your e-mail, your Skoob username and your reading data: avoid sharing them before renaming them. The CSV files are meant for importing and contain no personal data besides the identifying name.

## Language

The page opens in the language saved in `.env`, and the **PT** and **EN** buttons in the corner switch it at any time. When the `.env` has no `LANGUAGE` yet, it starts in **Português (Brasil)**; the choice is saved in the `LANGUAGE` line and the next runs start in that language. Every text and log message uses the chosen language.

## Configuration (`.env`)

| Variable | Required | What it is |
|---|---|---|
| `EMAIL` | yes | e-mail of your Skoob account |
| `PASSWORD` | no | your password, if you want to keep it in the file; without it the program asks on the page. It is the only case where the password reaches the disk, and the line is left empty after the login |
| `TOKEN_CLIENT` | yes, when there is no `PASSWORD` | JWT token copied from an authenticated browser session |
| `USERID` | no | your profile code; read and fixed automatically |
| `SKOOB_USERNAME` | no | your profile name; read and fixed automatically |
| `SKOOB_REQUEST_DELAY` | no | seconds between books (default `2`) |
| `SKOOB_RETRY_INCOMPLETE_DAYS` | no | days before a book's ISBN is searched again (default `7`) |
| `SKOOB_CHECKPOINT_EVERY` | no | books between JSON writes during the export (default `10`; `0` disables) |
| `LANGUAGE` | no | text language: `en` or `pt`; empty asks on the next run and saves the answer |

`EMAIL` is the only line worth filling in by hand: the page already asks and saves the e-mail on the first login, and the console menu uses that line as the suggested value.

## Common problems

| Message / symptom | Likely cause | What to do |
|---|---|---|
| the program closes immediately (Windows) | window opened by a double-click elsewhere | open **PowerShell** in the executable folder, run `.\skoob-library-exporter.exe` and read the last message before "Press Enter to close" |
| token rejected by the server | expired or badly copied token | copy it again from DevTools, or go back to `EMAIL` + `PASSWORD` |
| asks for the password on every run | the token was not saved | check that the `.env` is in the program folder and that the file is not read-only |
| books listed without ISBN | the edition has no ISBN registered on Skoob | not an error; the program tries again after `SKOOB_RETRY_INCOMPLETE_DAYS` days |
| requests failing one after another | Skoob is throttling the pace | raise `SKOOB_REQUEST_DELAY` (for example `5`) in the `.env` and run again |

Errors while installing or logging in are in the [installation](installation.en-US.md#if-something-fails-during-installation).

## Quick questions

**Do I need to install Python?**
On Windows, no: the `.exe` already carries everything the program needs. On Linux, yes, and the [installation](installation.en-US.md#1-check-python) shows how to check and install it.

**Does running it again download everything twice?**
No. Only new and incomplete books are fetched; complete ones are kept.

**Does it work over SSH or without a graphical interface?**
Yes, with `--terminal`: the program runs in the console, opens no browser and talks only to the Skoob API. In the normal mode it serves a page on `127.0.0.1`, which needs a browser on the same machine.

**Can I use someone else's shelf?**
No. The program exports only the shelf of the account you sign in with.
