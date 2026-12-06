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

Summary: download the executable from the [Releases tab](https://github.com/rhobernardi/reading-tracker/releases), put it in a folder of your own, fill `.env` with your e-mail and password (or the token) and run it. On Linux the program runs with Python 3.9+.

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
- If you would rather not store the password, use the alternative `TOKEN_CLIENT`: log in to the site yourself, paste the token from your browser session and leave the password out of the file (the installation guides show how to do it step by step).

The JSON files written to `out/` contain your ID, your e-mail, your Skoob username and your reading data. Avoid sharing them without renaming them first.

The CSV files are ready for importing and contain no personal data other than the name used for identification. Rename them before importing into other sites.

### Usage

Once `.env` is configured, the program opens a menu:

```
 [1] Check local Skoob database
 [2] Export Skoob library
 [3] Generate Goodreads CSV file to import
 [4] Export Skoob library and generate Goodreads CSV
 [0] Exit
```

- **[1]** checks the existing JSON and lists the books without an ISBN.
- **[2]** exports the library to JSON.
- **[3]** builds the CSV from the JSON already exported.
- **[4]** does both at once — the recommended choice on the first run.

The program waits about 2 seconds between books (configurable through `SKOOB_REQUEST_DELAY`) to avoid overloading Skoob, so a large shelf can take a few minutes.

### Configuration (`.env`)

| Variable | Required | Meaning |
|---|---|---|
| `EMAIL` | yes | e-mail of your Skoob account |
| `PASSWORD` | no | your password; with the e-mail, it lets the program log in by itself |
| `TOKEN_CLIENT` | yes, when there is no `PASSWORD` | JWT token copied from an authenticated browser session |
| `USERID` | no | your profile code; read and corrected automatically |
| `SKOOB_USERNAME` | no | your profile name; read and corrected automatically |
| `SKOOB_REQUEST_DELAY` | no | seconds between books (default `2`) |
| `SKOOB_RETRY_INCOMPLETE_DAYS` | no | days before an ISBN lookup is retried (default `7`) |

Only `EMAIL` and (`PASSWORD` or `TOKEN_CLIENT`) have to be filled in by hand.

### Known limitations

- Books with no ISBN registered on Skoob are not an error: they are listed at the end of the run with an empty ISBN, and the program tries again after `SKOOB_RETRY_INCOMPLETE_DAYS`. You can also try changing your book to an edition that has an ISBN on the Skoob website. After that, just run the program again and it updates your list automatically.
- The CSV fills the Goodreads columns Skoob actually has (title, author, ISBN, rating, status, dates); the others stay empty.
- The token expires (about 30 days), but the program generates a new one automatically as long as `EMAIL` + `PASSWORD` are set.
- There is no way to pull the reading progress records, since that data comes from the website and not from the mobile app. It only gives you the list of books with each book's information and the "Want to Read", "Reading", "Read" shelves.
- I have not tested authentication with Skeelo, only with a Skoob e-mail and password. But any authentication method can retrieve the `TOKEN_CLIENT` and authenticate normally.

---

## Author

Made by **Rodrigo Bernardi** ([@rhobernardi](https://github.com/rhobernardi)).
