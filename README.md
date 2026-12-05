# Reading tracker
A Python script to create Skoob JSON backup and a csv file to import in Goodreads app.

## Create environment to run
```
git clone https://github.com/rhobernardi/reading-tracker.git
python3 -m venv reading-tracker
cd reading-tracker
source bin/activate

pip install -r requirements.txt
python3 -m playwright install chromium
```

The book pages are behind Cloudflare, so the scraper uses a Chromium window
(Playwright) to read them. If the challenge blocks the headless window, run with
`SKOOB_HEADLESS=false` to see it on screen.

## Run the scraper
```
python3 skoob.py
```

## TODO
- Solve all TODOs
- Improvements
- Bugbounty and Bugfix
