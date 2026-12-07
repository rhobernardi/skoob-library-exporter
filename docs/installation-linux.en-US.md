# Installation guide — Linux

This guide takes you from the download to the CSV file ready to import into Goodreads.

[Versão em português](installation-linux.pt-BR.md) · [README](../README.md)

---

## Before you start

- A 64-bit Linux distribution (Ubuntu, Debian, Fedora, Arch, openSUSE or similar).
- Python **3.9 or newer**, with the `venv` module and `pip`.
- A terminal and `tar` (or `unzip`, if you prefer the ZIP).
- A Skoob account with your bookshelf on it.
- An internet connection.

> On Linux the program ships as source code: the `.exe` in the Releases tab is Windows only. Here you download the code, create a virtual environment and run it with Python.

Check what is already on your machine:

```
python3 --version
python3 -m venv --help > /dev/null && echo "venv ok"
```

If the version is older than 3.9 or `venv` is missing, install it with your distribution's command:

| Distribution | Command |
|---|---|
| Ubuntu / Debian / Mint | `sudo apt update && sudo apt install -y python3 python3-venv python3-pip` |
| Fedora | `sudo dnf install -y python3 python3-pip` |
| Arch / Manjaro | `sudo pacman -S --needed python` |
| openSUSE | `sudo zypper install python3 python3-pip` |

---

## Step 1 — Download the program from the Releases tab

1. Open the repository on GitHub: <https://github.com/rhobernardi/skoob-library-exporter>
2. Click the **Releases** tab (or go to `https://github.com/rhobernardi/skoob-library-exporter/releases`).
3. In the latest release, open the **Assets** section.
4. Download **Source code (tar.gz)** — or **Source code (zip)**, if you prefer.

> 📷 **Image:** save the screenshot at `docs/images/linux/en-US/01-releases.png`
> <!-- ![GitHub Releases tab](images/linux/en-US/01-releases.png) -->

> 📷 **Image:** save the screenshot at `docs/images/linux/en-US/02-assets.png`
> <!-- ![Source code in the assets list](images/linux/en-US/02-assets.png) -->

---

## Step 2 — Extract the archive

In a terminal, go to the folder where the download landed (`~/Downloads` usually) and extract it:

```
cd ~/Downloads
tar -xzf skoob-library-exporter-*.tar.gz
```

If you downloaded the ZIP:

```
cd ~/Downloads
unzip skoob-library-exporter-*.zip
```

That creates a folder such as `skoob-library-exporter-<version>`. Move it somewhere permanent, where you want to keep the program and its data:

```
mv skoob-library-exporter-* ~/skoob-library-exporter
cd ~/skoob-library-exporter
ls
```

You should see `skoob_exporter.py`, `requirements.txt`, `env-template` and the installation scripts.

> 📷 **Image:** save the screenshot at `docs/images/linux/en-US/03-terminal-extract.png`
> <!-- ![Extracting in the terminal](images/linux/en-US/03-terminal-extract.png) -->

---

## Step 3 — Create the virtual environment and install the dependencies

Inside the project folder:

```
python3 -m venv skoob_export
source skoob_export/bin/activate
pip install -r requirements.txt
```

`source` activates the virtual environment: your prompt starts showing `(skoob_export)`. The dependencies live there, isolated from the system Python.

If `python3 -m venv` fails with an `ensurepip` or `venv` error, install the `python3-venv` package (see the table above) and repeat.

> 📷 **Image:** save the screenshot at `docs/images/linux/en-US/04-terminal-install.png`
> <!-- ![Installing the dependencies](images/linux/en-US/04-terminal-install.png) -->

---

## Step 4 — Create the `.env` file

Copy the configuration template:

```
cp env-template .env
chmod 600 .env
```

`chmod 600` makes the file readable only by you — it holds your credentials.

> 📷 **Image:** save the screenshot at `docs/images/linux/en-US/05-terminal-env.png`
> <!-- ![Creating .env](images/linux/en-US/05-terminal-env.png) -->

---

## Step 5 — Fill in `.env`

Open the file in the editor you prefer (`nano` here):

```
nano .env
```

Its initial content is:

```
EMAIL=email@email.com
USERID=profile_code_like_7345a1ce0df52513449ba330
SKOOB_USERNAME=optional_name_filled_automatically
TOKEN_CLIENT=login_and_paste_jwt_token_here
PASSWORD=optional_skoob_password
SKOOB_RETRY_INCOMPLETE_DAYS=7
```

Fill in **only** the e-mail and **one** of the two authentication methods.

### Option 1 (simplest): e-mail + password

```
EMAIL=your-email@example.com
PASSWORD=your-skoob-password
```

With those two lines the program logs in by itself, stores the token in `.env` and renews it when it expires. The downside is the password in plain text in the file.

### Option 2 (safer): e-mail + token

Keep `PASSWORD` as it is and paste the token:

1. Log in to Skoob in your browser as usual.
2. Press **F12** to open DevTools.
3. Open the **Network** tab.
4. Reload the page and click any request to `prd-api.skoob.com.br`.
5. Under **Headers** → **Request Headers**, find the `Authorization` header.
6. Copy **only the value** (the text starting with `eyJ...`, without the word `Bearer`).
7. Paste it after the equals sign, with no spaces and no quotes:

```
TOKEN_CLIENT=eyJhbGciOi...
```

**Do not fill** `USERID` or `SKOOB_USERNAME`: the program reads both from your account on every run and corrects the file itself.

Save and leave the editor (`Ctrl + O`, **Enter**, `Ctrl + X` in `nano`).

> 📷 **Image:** save the screenshot at `docs/images/linux/en-US/06-env-filled.png`
> <!-- ![Filled .env file](images/linux/en-US/06-env-filled.png) -->

> 📷 **Image:** save the screenshot at `docs/images/linux/en-US/07-devtools-token.png`
> <!-- ![Token in DevTools](images/linux/en-US/07-devtools-token.png) -->

---

## Step 6 — Run the program

With the virtual environment active, inside the project folder:

```
python3 skoob_exporter.py
```

Or, without activating it, calling its Python directly:

```
./skoob_export/bin/python skoob_exporter.py
```

The program validates the configuration, logs in and opens the menu:

```
========================================
       SKOOB LIBRARY EXPORTER
========================================

 User: your-email@example.com

 [1] Check local Skoob database
 [2] Export Skoob library
 [3] Generate Goodreads CSV file to import
 [4] Export Skoob library and generate Goodreads CSV
 [0] Exit
========================================
Choose an option:
```

> 📷 **Image:** save the screenshot at `docs/images/linux/en-US/08-menu.png`
> <!-- ![Program menu](images/linux/en-US/08-menu.png) -->

> **If a red error shows up:** check [Common problems](#common-problems) before going on.

---

## Step 7 — Export the library

Type **`4`** and press **Enter** to export the shelf and build the CSV in a single pass. That is the recommended choice on the first run.

If you prefer separate steps, type **`2`** (JSON only) and then **`3`** (CSV only).

The program shows a progress bar while it fetches each book and waits about 2 seconds between books so it does not overload Skoob — a large shelf can take a few minutes. At the end it lists what changed since the previous backup and warns about any book left without an ISBN.

> 📷 **Image:** save the screenshot at `docs/images/linux/en-US/09-exporting.png`
> <!-- ![Export progress bar](images/linux/en-US/09-exporting.png) -->

---

## Step 8 — Generate the Goodreads CSV

If you used option **`4`**, the CSV was already generated in the previous step. If you used **`2`**, type **`3`** now and press **Enter**.

> 📷 **Image:** save the screenshot at `docs/images/linux/en-US/10-csv-generated.png`
> <!-- ![CSV generated message](images/linux/en-US/10-csv-generated.png) -->

---

## Step 9 — Find the generated files

Both files are in the `out/` folder, inside the project folder:

```
out/skoob-data-<userid>-<username>.json
out/goodreads-library-<userid>-<username>.csv
```

To list them:

```
ls -lh out/
```

The `.csv` is the file you import into Goodreads (**My Books → Import and export**). The `.json` is your backup.

> 📷 **Image:** save the screenshot at `docs/images/linux/en-US/11-out-folder.png`
> <!-- ![out folder with the files](images/linux/en-US/11-out-folder.png) -->

Done: the CSV is generated and ready to import.

---

## Alternative: one single command

If you would rather not do steps 2 to 6 by hand, the project has a script that does everything: it checks Python and Git, clones the repository (or updates an existing clone), creates the virtual environment, copies `env-template` to `.env`, installs the dependencies and starts the program.

It needs **Git** installed and clones the project into `~/skoob-library-exporter` by default:

```
cd ~/Downloads
bash install-linux.sh                          # installs into ~/skoob-library-exporter
bash install-linux.sh ~/tools/skoob            # or into another folder
```

The script never runs `sudo`: if Python 3.9+, the `venv` module or Git is missing, it prints your distribution's install command and stops. After running it, continue at step 5 (fill in `.env`) — it starts the program with the file already created.

> 📷 **Image:** save the screenshot at `docs/images/linux/en-US/12-install-script.png`
> <!-- ![install-linux.sh running](images/linux/en-US/12-install-script.png) -->

---

## Quick questions

**Where is my password stored?**
In `.env`, in plain text, on your machine. Nothing leaves it: the program only talks to Skoob itself. If you would rather not keep the password, use `TOKEN_CLIENT`.

**Do I have to activate the virtual environment every time?**
Yes, or call `./skoob_export/bin/python skoob_exporter.py` directly. The environment holds the dependencies; the system Python does not.

**Does running it again download everything again?**
No. The JSON is updated: books that are already complete are not fetched again, only new and incomplete ones. To force a full download, delete `out/skoob-data-*.json`.

**Does it work over SSH or without a graphical interface?**
Yes. The program is a command-line tool and talks only to the Skoob API: it never opens a browser and does not need a window.

---

## Common problems

| Message / symptom | Likely cause | What to do |
|---|---|---|
| `python3: command not found` | Python is not installed | install it with your distribution's command (table at the top) |
| `ensurepip is not available` / `venv` error | the `python3-venv` package is missing | `sudo apt install -y python3-venv` and repeat step 3 |
| `EMAIL is not set in env file` | `EMAIL` is empty | fill in `EMAIL` in `.env` and save |
| `Set EMAIL and PASSWORD ... or paste the TOKEN_CLIENT` | no valid password and no token | fill in `PASSWORD` or paste a fresh `TOKEN_CLIENT` into `.env` |
| 401 error on login | wrong password | check the password; if the account only signs in with an e-mailed code, use `TOKEN_CLIENT` |
| 404 error on login | e-mail not registered | check the account e-mail |
| token rejected by the server | expired or badly copied token | copy it again from DevTools, or go back to `EMAIL` + `PASSWORD` |
| books listed without an ISBN | the edition has no ISBN registered on Skoob | not an error; it is retried after `SKOOB_RETRY_INCOMPLETE_DAYS` days |
| requests failing one after another | Skoob is rate-limiting the run | raise `SKOOB_REQUEST_DELAY` (for example `5`) in `.env` and run again |
| `Permission denied` when running the script | the file lost its execute permission | run it with `bash install-linux.sh` |
