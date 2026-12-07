# Skoob Library Exporter

**English** · [Versão em português](../README.md)

---

## Installation

Pick the guide for your system:

| System | Guide |
|---|---|
| Windows | [Installation guide — Windows (English)](installation-windows.en-US.md) · [Português](installation-windows.pt-BR.md) |
| Linux | [Installation guide — Linux (English)](installation-linux.en-US.md) · [Português](installation-linux.pt-BR.md) |

The guides take you from the download on the Releases tab to the CSV file ready to import into Goodreads, with a placeholder for the screenshot of each step.

Summary: download the executable from the [Releases tab](https://github.com/rhobernardi/skoob-library-exporter/releases), put it in a folder of your own, fill `.env` with your e-mail and password (or the token) and run it. On Linux the program runs with Python 3.9+.

---

## What the Skoob Library Exporter is

Skoob Library Exporter is a Python command-line program that reads **your own Skoob bookshelf** and produces two files:

| File | Purpose |
|---|---|
| `out/skoob-data-<userid>-<username>.json` | backup of your bookshelf, with reading status, dates, format and ISBN for each book |
| `out/goodreads-library-<userid>-<username>.csv` | your library in the Goodreads import format |

You run the program, pick what you want from the menu, and it fetches the data from your account book by book. The JSON is **updated** on every run (only new or incomplete books are fetched again) and the CSV is always built from it.

### What it is NOT

**Skoob Library Exporter is not a scraper.**

It does not crawl the website, does not bypass authentication, does not send anonymous requests to public pages, and does not download other people's shelves. It exports **only your library**, through the Skoob API endpoints, using **your** authenticated account.

That makes two things mandatory:

1. **Having a Skoob account** — there is no library to export otherwise;
2. **Authenticating with it** — without a valid login Skoob does not return your shelf.

### Where your e-mail and password are stored

Your credentials stay **on your machine only**, in a plain-text `.env` environment file, next to the program (or next to the executable on Windows).

- The `.env` file **is not sent anywhere**: the program has no server, no telemetry and no third-party upload.
- The e-mail and password are used in exactly one place: the login request to Skoob itself, which returns an access token. That token is what the program uses to read your shelf.
- `.env` is listed in the project's `.gitignore`, so it never reaches Git.
- **The password does not have to be in the file.** When there is no valid token, the program asks for the e-mail and the password in the terminal, printing one `*` per character. What you type there exists only in memory, during the request: nothing is written. The file keeps the e-mail and the token.
- If you write `PASSWORD` into `.env` yourself, then the password is in plain text on disk — that is the only path where it reaches the file.
- If you would rather not type the password either, use the alternative `TOKEN_CLIENT`: log in to the site yourself and paste the token from your browser session (the installation guides show how to do it step by step).

The JSON files written to `out/` contain your ID, your e-mail, your Skoob username and your reading data. Avoid sharing them without renaming them first.

The CSV files are ready for importing and contain no personal data other than the name used for identification. Rename them before importing into other sites.

### Language

The first screen asks for the language: **Português (Brasil)**, the default (just press Enter), or **English**. Every text and log line uses the chosen language, and the choice is saved in `LANGUAGE` in `.env`: later runs start in that language without asking. To change it, edit the `LANGUAGE` line (or clear its value) and run again.

### Usage

Once `.env` is configured, the program opens a menu:

```
 [1] Check local Skoob database
 [2] Export Skoob library
 [3] Generate Goodreads CSV file to import
 [4] Export Skoob library and generate Goodreads CSV
 [0] Exit
```

- **[1]** compares the existing JSON with the Skoob shelf: it shows how many books are up to date and how many will be fetched, and lists the books without an ISBN. It writes nothing.
- **[2]** exports the library to JSON.
- **[3]** builds the CSV from the JSON already exported.
- **[4]** does both at once — the recommended choice on the first run.

The JSON is written to disk every 10 books (`SKOOB_CHECKPOINT_EVERY`) and also when the run is interrupted by a network error, Ctrl+C or any failure: what was already fetched is not lost, and the next run continues from there. The write is atomic (a temporary file renamed at the end), so an interruption during the write does not corrupt the file.

The program waits about 2 seconds between books (configurable through `SKOOB_REQUEST_DELAY`) to avoid overloading Skoob, so a large shelf can take a few minutes.

### Configuration (`.env`)

| Variable | Required | Meaning |
|---|---|---|
| `EMAIL` | yes | e-mail of your Skoob account |
| `PASSWORD` | no | your password, if you want to keep it in the file; without it the program asks in the terminal. The only path where the password reaches the disk |
| `TOKEN_CLIENT` | yes, when there is no `PASSWORD` | JWT token copied from an authenticated browser session |
| `USERID` | no | your profile code; read and corrected automatically |
| `SKOOB_USERNAME` | no | your profile name; read and corrected automatically |
| `SKOOB_REQUEST_DELAY` | no | seconds between books (default `2`) |
| `SKOOB_RETRY_INCOMPLETE_DAYS` | no | days before an ISBN lookup is retried (default `7`) |
| `SKOOB_CHECKPOINT_EVERY` | no | books between JSON writes during the export (default `10`; `0` disables) |
| `LANGUAGE` | no | language of the texts: `en` or `pt`; empty asks on the next run and saves the answer |

Only `EMAIL` has to be filled in by hand: with it, the program asks for the password in the terminal when there is no valid token.

### Known limitations

- Books with no ISBN registered on Skoob are not an error: they are listed at the end of the run with an empty ISBN, and the program tries again after `SKOOB_RETRY_INCOMPLETE_DAYS`. You can also try changing your book to an edition that has an ISBN on the Skoob website. After that, just run the program again and it updates your list automatically.
- The CSV fills the Goodreads columns Skoob actually has (title, author, ISBN, rating, status, dates); the others stay empty.
- The token expires (about 30 days); when that happens the program uses `PASSWORD` from the file if it is there, and otherwise asks for the password in the terminal and saves the new token.
- There is no way to pull the reading progress records, since that data comes from the website and not from the mobile app. It only gives you the list of books with each book's information and the "Want to Read", "Reading", "Read" shelves.
- I have not tested authentication with Skeelo, only with a Skoob e-mail and password. But any authentication method can retrieve the `TOKEN_CLIENT` and authenticate normally.

### Planned improvements

Not implemented yet, in priority order:

- **Passwordless login.** The Skoob website signs in with a link sent by e-mail. Automating it would mean asking for that link and extracting the token it carries; the request behind the link is undocumented, so the program does not imitate it.
- **Store the token in the OS keyring** (Windows Credential Manager, Secret Service on Linux) instead of a plain text `.env`.
- **Renew the token before it expires**, not only when a run starts.
- **A `--dry-run` mode** that reads the shelf and reports the changes without writing.

---

## Author

Made by **Rodrigo Bernardi** ([@rhobernardi](https://github.com/rhobernardi)).
