# Skoob Library Exporter

[Versão em português](../README.md) · **English**

The Skoob Library Exporter is a Python program with a local page in the browser, that reads **your Skoob bookshelf** and writes two files into the `out/` folder:

| File | What it is for |
|---|---|
| `out/skoob-data-<userid>-<username>.json` | a backup of your shelf, with each book's reading status, dates, format and ISBN |
| `out/goodreads-library-<userid>-<username>.csv` | your library in the Goodreads import format |

You run the program, pick what you want in the menu, and it fetches your account data book by book. The JSON is the database: it is **updated** on every run (only new or incomplete books are fetched again), and the CSV is always built from it.

## What it is NOT

**The Skoob Library Exporter is not a scraper.**

It does not crawl the site, does not bypass authentication, does not send anonymous requests to public pages and does not download anyone else's shelf. It exports **only your library**, using the Skoob API endpoints with **your** authenticated account.

That is why two things are required:

1. **A Skoob account** — there is no library to export without one;
2. **A login with it** — without a valid login Skoob does not hand over your shelf.

## Documentation

| What you want | Open |
|---|---|
| **Install** on Windows or Linux | [Installation](installation.en-US.md) |
| **Use** the program: menu, password, `.env`, language | [How to use](usage.en-US.md) |
| **Disclaimer**: what the project really does, where your data lives and what its limits are | [Disclaimer](disclaimer.en-US.md) |

If this is your first time, start with the installation guide: it ends with the program open on the menu, and the usage guide continues from there. You do not need to have seen GitHub before — the guides are clickable and written step by step.

## Planned improvements

Not implemented yet, in order of priority:

- **Passwordless login.** The Skoob website signs in with a link sent by e-mail. Automating it would mean requesting the link and extracting the token it carries; the request behind the link is undocumented, so the program does not imitate it.
- **Store the token in the system vault** (Windows Credential Manager, Secret Service on Linux) instead of plain-text `.env`.
- **Renew the token before it expires**, not only when a run starts.
- **A `--dry-run` mode**, which reads the shelf and shows the changes without writing anything.

## Author

Made by **Rodrigo Bernardi** ([@rhobernardi](https://github.com/rhobernardi)).
