# Reading tracker
A Python script to create Skoob JSON backup and a csv file to import in Goodreads app.

## Create environment to run
```
git clone https://github.com/rhobernardi/reading-tracker.git
python3 -m venv reading-tracker
cd reading-tracker
source bin/activate

pip install -r requirements.txt
python3 -m playwright install chromium   # only needed for SKOOB_BROWSER_FALLBACK=true
```

ISBN-10 and ISBN-13 come from the book API, which is not behind Cloudflare.
Some editions have no ISBN registered on Skoob: those books are listed at the
end of the run with an empty ISBN, and the Chromium window (Playwright) is only
used for them when `SKOOB_BROWSER_FALLBACK=true`. The book pages are behind
Cloudflare, so that fallback needs a visible window: run with
`SKOOB_HEADLESS=false` and solve the challenge by hand.

Optional settings:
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
