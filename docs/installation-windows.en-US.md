# Installation guide — Windows

This guide takes you from the download to the CSV file ready to import into Goodreads.

[Versão em português](installation-windows.pt-BR.md) · [README](../README.md)

---

## Before you start

- Windows 10 or 11 (64-bit).
- A Skoob account with your bookshelf on it.
- An internet connection.
- **Python is not required**: the executable already contains everything the program needs.

The program ships as a single Windows executable. There is no installer: you download the file, put it in a folder of your own and run it.

---

## Step 1 — Download the program from the Releases tab

1. Open the repository on GitHub: <https://github.com/rhobernardi/skoob-library-exporter>
2. Click the **Releases** tab (on the right column, or go to `https://github.com/rhobernardi/skoob-library-exporter/releases`).
3. In the latest release, open the **Assets** section.
4. Download the file:

| File | What it is |
|---|---|
| `skoob-library-exporter.exe` | the whole program, in a single file |

> 📷 **Image:** save the screenshot at `docs/images/windows/en-US/01-releases.png`
> <!-- ![GitHub Releases tab](images/windows/en-US/01-releases.png) -->

> 📷 **Image:** save the screenshot at `docs/images/windows/en-US/02-assets.png`
> <!-- ![Release assets list](images/windows/en-US/02-assets.png) -->

> **If the Assets section is empty:** use the **Source code (zip)** link of the same release (or **Code → Download ZIP** on the repository) and follow [Appendix: install from the ZIP](#appendix-install-from-the-zip) at the end of this guide.

---

## Step 2 — Put the program in a folder

1. Create a folder of your own for the program, for example `Documents\skoob-library-exporter`. **Do not** run it from inside the Downloads folder or from inside the ZIP: the program writes `.env` and the `out\` folder next to itself.
2. Move `skoob-library-exporter.exe` into that folder.
3. If Windows blocks the file, right-click it → **Properties** → check **Unblock** → **OK**.
4. If the blue **"Windows protected your PC"** screen appears when you open the program, click **More info** and then **Run anyway**. It shows up because the executable has no paid code-signing certificate; it is the standard warning for downloaded programs.

> 📷 **Image:** save the screenshot at `docs/images/windows/en-US/03-portable-folder.png`
> <!-- ![Executable in its folder](images/windows/en-US/03-portable-folder.png) -->

> 📷 **Image:** save the screenshot at `docs/images/windows/en-US/04-smartscreen.png`
> <!-- ![SmartScreen warning](images/windows/en-US/04-smartscreen.png) -->

---

## Step 3 — First run (the program creates `.env`)

1. Double-click `skoob-library-exporter.exe`.
2. On the first run it **does not export anything**: it creates the `.env` configuration file next to the executable and prints:

```
A new .env was created next to the executable.
Set EMAIL and PASSWORD (or TOKEN_CLIENT) in it and run again.
Press Enter to close...
```

3. Press **Enter** to close it.

The `.env` file sits in the same folder as the `.exe`:

```
<executable folder>\.env
```

> 📷 **Image:** save the screenshot at `docs/images/windows/en-US/05-first-run.png`
> <!-- ![First run creating .env](images/windows/en-US/05-first-run.png) -->

> **Tip:** to open that folder quickly, press **Win + R**, paste the executable folder path and press **Enter**.

---

## Step 4 — Fill in `.env`

Open `.env` in Notepad (right-click → **Open with** → **Notepad**). Its initial content is:

```
EMAIL=email@email.com
USERID=profile_code_like_7345a1ce0df52513449ba330
SKOOB_USERNAME=optional_name_filled_automatically
TOKEN_CLIENT=login_and_paste_jwt_token_here
PASSWORD=optional_skoob_password
SKOOB_RETRY_INCOMPLETE_DAYS=7
```

Fill in **only** the e-mail and **one** of the two authentication methods:

### Option 1 (simplest): e-mail + password

```
EMAIL=your-email@example.com
PASSWORD=your-skoob-password
```

With those two lines the program logs in by itself, gets a token and writes it back into `.env`. When the token expires it is renewed automatically. The downside is that the password sits in plain text in the file.

### Option 2 (safer): e-mail + token

Leave `PASSWORD` as it is and paste the token:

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

> 📷 **Image:** save the screenshot at `docs/images/windows/en-US/06-env-filled.png`
> <!-- ![Filled .env file](images/windows/en-US/06-env-filled.png) -->

> 📷 **Image:** save the screenshot at `docs/images/windows/en-US/07-devtools-token.png`
> <!-- ![Token in DevTools](images/windows/en-US/07-devtools-token.png) -->

**Do not fill** `USERID` or `SKOOB_USERNAME`: the program reads both from your account on every run and corrects the file itself.

Save the file (**Ctrl + S**) and close Notepad.

---

## Step 5 — Run the program

Double-click the `.exe` again. It now validates the configuration, logs in and shows the menu:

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

> 📷 **Image:** save the screenshot at `docs/images/windows/en-US/08-menu.png`
> <!-- ![Program menu](images/windows/en-US/08-menu.png) -->

> **If a red error shows up:** check [Common problems](#common-problems) before going on.

---

## Step 6 — Export the library

Type **`4`** and press **Enter** to export the shelf and build the CSV in a single pass. That is the recommended choice on the first run.

If you prefer separate steps, type **`2`** (JSON only) and then **`3`** (CSV only).

The program shows a progress bar while it fetches each book. It waits about 2 seconds between books so it does not overload Skoob, so a large shelf can take a few minutes. At the end it lists what changed since the previous backup and warns about any book left without an ISBN.

> 📷 **Image:** save the screenshot at `docs/images/windows/en-US/09-exporting.png`
> <!-- ![Export progress bar](images/windows/en-US/09-exporting.png) -->

---

## Step 7 — Generate the Goodreads CSV

If you used option **`4`**, the CSV was already generated in the previous step. If you used **`2`**, type **`3`** now and press **Enter**.

> 📷 **Image:** save the screenshot at `docs/images/windows/en-US/10-csv-generated.png`
> <!-- ![CSV generated message](images/windows/en-US/10-csv-generated.png) -->

---

## Step 8 — Find the generated files

Both files are in the `out\` folder, created next to the `.exe`:

```
<executable folder>\out\skoob-data-<userid>-<username>.json
<executable folder>\out\goodreads-library-<userid>-<username>.csv
```

The `.csv` is the file you import into Goodreads (**My Books → Import and export**). The `.json` is your backup.

> 📷 **Image:** save the screenshot at `docs/images/windows/en-US/11-out-folder.png`
> <!-- ![out folder with the files](images/windows/en-US/11-out-folder.png) -->

To open the folder quickly, press **Win + R** and paste the executable folder path followed by `\out`.

Done: the CSV is generated and ready to import.

---

## Quick questions

**Do I need Python?**
No, the `.exe` already contains everything the program needs. Only the ZIP route needs Python, and the script in the appendix installs it for you.

**Where is my password stored?**
In `.env`, in plain text, on your machine. Nothing leaves it: the program only talks to Skoob itself. If you would rather not keep the password, use `TOKEN_CLIENT`.

**Does running it again download everything again?**
No. The JSON is updated: books that are already complete are not fetched again, only new and incomplete ones. To force a full download, delete `out\skoob-data-*.json`.

**Where do I see what changed on my shelf?**
At the end of each export the program lists added, updated and removed books.

---

## Common problems

| Message / symptom | Likely cause | What to do |
|---|---|---|
| `EMAIL is not set in env file` | `EMAIL` is empty | fill in `EMAIL` in `.env` and save |
| `Set EMAIL and PASSWORD ... or paste the TOKEN_CLIENT` | no valid password and no token | fill in `PASSWORD` or paste a fresh `TOKEN_CLIENT` into `.env` |
| 401 error on login | wrong password | check the password; if the account only signs in with an e-mailed code, use `TOKEN_CLIENT` |
| 404 error on login | e-mail not registered | check the account e-mail |
| token rejected by the server | expired or badly copied token | copy it again from DevTools, or go back to `EMAIL` + `PASSWORD` |
| the program closes immediately | window opened by a double-click elsewhere | open **PowerShell** in the executable folder, run `.\skoob-library-exporter.exe` and read the last message before "Press Enter to close" |
| books listed without an ISBN | the edition has no ISBN registered on Skoob | not an error; it is retried after `SKOOB_RETRY_INCOMPLETE_DAYS` days |
| requests failing one after another | Skoob is rate-limiting the run | raise `SKOOB_REQUEST_DELAY` (for example `5`) in `.env` and run again |

For more detail, run the program from **PowerShell** in the executable folder so the full log stays in the terminal.

---

## Appendix: install from the ZIP

Use this route when the release has no `.exe` file, or when you want the full project.

1. Download **Source code (zip)** from the release (or **Code → Download ZIP** on the repository).
2. Extract the ZIP into a folder of your own (do not run anything from inside the ZIP).
3. Enter the extracted folder and double-click `install-windows.ps1`, or open **PowerShell** there and run:

```
powershell -ExecutionPolicy Bypass -File install-windows.ps1
```

The script checks for Python 3.9+ (installing it with `winget` when missing), creates the `skoob_export` virtual environment, copies `env-template` to `.env`, installs the dependencies, opens `.env` in Notepad for you to fill in and starts the program. From there, steps 4 to 8 of this guide are the same, with the files written to the `out\` folder inside the extracted folder.

> 📷 **Image:** save the screenshot at `docs/images/windows/en-US/12-install-script.png`
> <!-- ![install-windows.ps1 running](images/windows/en-US/12-install-script.png) -->
