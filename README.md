# Reading tracker
A Python script to create Skoob JSON backup and a csv file to import in Goodreads app.

## Create environment to run
```
git clone https://github.com/rhobernardi/reading-tracker.git
python3 -m venv reading-tracker
cd reading-tracker
source bin/activate

pip install -r requirements.txt
python3 -m playwright install chromium   # needed to read the token and for SKOOB_BROWSER_FALLBACK=true
```

ISBN-10 and ISBN-13 come from the book API, which is not behind Cloudflare.
Some editions have no ISBN registered on Skoob: those books are listed at the
end of the run with an empty ISBN, and the Chromium window (Playwright) is only
used for them when `SKOOB_BROWSER_FALLBACK=true`. The book pages are behind
Cloudflare, so that fallback needs a visible window: run with
`SKOOB_HEADLESS=false` and solve the challenge by hand.

`TOKEN_CLIENT` can be left empty or expired: the script opens a Chromium window,
waits for you to log in to Skoob, takes the session JWT from the requests the page
makes (or from its storage) and writes it to `.env`. Only the expiration date is
logged, never the token itself. A valid token in `.env` skips the browser.

If `PASSWORD` is also set, the script logs in with `EMAIL` + `PASSWORD` against
`/api/v1/user/signin-by-password` (not behind Cloudflare) and saves the returned
token, so no window opens while the token is valid. The password stays in plain
text in the gitignored `.env`: leaving it out and letting the browser capture the
token is the safer option. Accounts without a Skoob password can only log in by
the e-mail code, so the browser is used for them.

`USERID` can be left empty as well: the script reads it from the logged in
profile (`GET /api/v1/user/me`) and writes it to `.env`.

Optional settings:
- `PASSWORD` - Skoob password, used to log in and get a token when the one in
  `.env` is missing or expired (default: not set, the browser is used instead).
- `SKOOB_REQUEST_DELAY` - seconds slept between books (default `2`), used to
  keep Skoob from blocking the requests.
- `SKOOB_BROWSER_FALLBACK` - `true` reads the book page in a browser when the
  API has no ISBN for that book (default `false`).
- `SKOOB_HEADLESS` - `false` shows the browser window (default `true`).

## Run the scraper
```
python3 skoob.py
```

## TODO
- Solve all TODOs
- Improvements
- Bugbounty and Bugfix
