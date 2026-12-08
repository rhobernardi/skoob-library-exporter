# Disclaimer

This document explains what the project really is, what it does with your data and what its limits are. To install, see the [installation](installation.en-US.md); to use it, the [usage guide](usage.en-US.md).

[Versão em português](disclaimer.pt-BR.md) · [README](../README.md)

---

## What this project is

- A **personal program**, with a local page in the browser, maintained by one person ([Rodrigo Bernardi](https://github.com/rhobernardi)), with no company behind it and **no guarantee that it works**.
- An exporter of **your own** Skoob shelf, which uses the site's API with your authenticated account.
- Open code, running **on your machine**. The page it shows runs on `127.0.0.1`, on this computer only, and there is no server on the internet: no telemetry, no analytics and your data goes to nobody.

## What it is not

- **It is not a scraper.** It does not crawl the site, does not read public pages in bulk, does not bypass authentication, captcha or Cloudflare and does not imitate an anonymous user's browsing.
- **It does not access anyone else's shelf.** It exports only the library of the account you sign in with.
- **It is not the official Skoob app** and has no link to Skoob. It is an independent project, made by a user.
- **It does not work without an account.** Without a valid login Skoob does not hand over the shelf, and the program has nowhere to get the data from.
- **It is not a service.** There is no hosting, no cloud database and no account anywhere: the only storage is the JSON file in the `out/` folder, on your computer.

## How it talks to Skoob

Every request goes to `prd-api.skoob.com.br`, with your account token, and no other server is contacted:

| What is read | When |
|---|---|
| your shelf (the full list of books and statuses) | once per export |
| each book's options (reading goal, format, dates) | one request per book that will be fetched |
| each book's ISBN | one request per book that will be fetched |
| your profile (user code and name) | on every run |
| the e-mail + password login | only when there is no valid token |

The program does **not** read each book's page on the website: it sits behind Cloudflare and the ISBN comes from the API. It also does not download covers, reviews or any other content.

## Your credentials and your data

- The `.env` stays on your machine and is in the project `.gitignore`: it never goes to Git.
- The e-mail and password are used only to ask Skoob itself for a token. That token is what the program uses to read the shelf, and it is the value saved in the `.env`.
- **The password only reaches the disk if you write `PASSWORD` in the `.env`.** Without that line, the program asks for the password on the local page (or in the terminal, with `--terminal`) when the token is no longer valid; what you type there exists only in memory, during the request, and is written nowhere. With that line filled in, the program deletes it from the file as soon as the login returns a token.
- The token expires in about 30 days. Renewing means logging in again (automatically, when there is a `PASSWORD`; through the page, when there is not).
- The files in `out/` contain personal data: your ID, your e-mail, your Skoob username and your reading history. Do not publish or share them before renaming or editing.
- The CSV files are meant for importing and carry no personal data besides the identifying name.

## Known limits

- **Books without an ISBN on Skoob** are not an error: they show up at the end of the run with an empty ISBN and the program tries again after `SKOOB_RETRY_INCOMPLETE_DAYS` days. You can also switch the book's edition on the Skoob website to one that has an ISBN and export again.
- **The CSV fills only the columns Skoob has** (title, author, ISBN, rating, status, dates); the remaining Goodreads columns stay empty.
- **Reading progress** (pages or percentage) is not exported: that data does not come from the API this program uses.
- **Authentication** was tested with a Skoob e-mail and password. Other sign-in methods (Skeelo, for example) were not tested, but any authenticated browser session can provide the `TOKEN_CLIENT`.
- **The API is not yours** and can change without notice: if Skoob changes endpoints or blocks the access, the program may stop working until it is updated.
- The default pace of 2 seconds between books (`SKOOB_REQUEST_DELAY`) exists so Skoob is not overloaded. Use the program sparingly and within the site's terms of use.
- **No warranty.** Back up the JSON in `out/`: it is the only copy of your data.

## Planned improvements

Not implemented yet — the list is in the [README](README.en-US.md#planned-improvements).

## Use and responsibility

The program is for personal use, on your own account. Whoever runs it is responsible for following the Skoob terms and for keeping the generated files in a safe place.
