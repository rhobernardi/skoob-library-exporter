# Installation

This guide installs the program on **Windows** or **Linux** and leaves it open on the menu. After it, follow the [usage guide](usage.en-US.md).

[Versão em português](installation.pt-BR.md) · [README](../README.md)

---

## Before you start

- A Skoob account with your bookshelf.
- An internet connection.
- A computer running **Windows** or **Linux**.
- **On Windows you do not need Python**: the program is a single executable file.

Pick the section for your system. Complete its whole installation and then the [Fill in the `.env`](#fill-in-the-env) section, which is the same on both.

---

## Windows

### 1. Download the program

1. Open the repository on GitHub: <https://github.com/rhobernardi/skoob-library-exporter>
2. Click the **Releases** tab on the right column — or go straight to <https://github.com/rhobernardi/skoob-library-exporter/releases>.
3. In the latest release, open the **Assets** section (the file list).
4. Download `skoob-library-exporter.exe`.

> 📷 **Image:** save the screenshot at `docs/images/windows/en-US/01-releases.png`
> <!-- ![GitHub Releases tab](images/windows/en-US/01-releases.png) -->

> 📷 **Image:** save the screenshot at `docs/images/windows/en-US/02-assets.png`
> <!-- ![Release assets](images/windows/en-US/02-assets.png) -->

> The **Assets** section must contain `skoob-library-exporter.exe`; if it is empty, download the previous release.

### 2. Put the program in a folder

1. Create a folder of your own for the program, for example `Desktop\skoob`. **Do not** run the executable from inside the Downloads folder or from inside the ZIP: the program writes `.env` and the `out\` folder next to itself.
2. Move `skoob-library-exporter.exe` into that folder.
3. If Windows blocks the file, right-click it → **Properties** → tick **Unblock** → **OK**.
4. If the blue **"Windows protected your PC"** screen appears, click **More info** and then **Run anyway**. It is the standard Windows warning for programs downloaded from the internet: the executable has no paid digital signature.

> 📷 **Image:** save the screenshot at `docs/images/windows/en-US/03-pasta-portatil.png`
> <!-- ![The executable in the chosen folder](images/windows/en-US/03-pasta-portatil.png) -->

> 📷 **Image:** save the screenshot at `docs/images/windows/en-US/04-smartscreen.png`
> <!-- ![SmartScreen warning](images/windows/en-US/04-smartscreen.png) -->

### 3. First run: the program creates the `.env`

1. Double-click `skoob-library-exporter.exe`.
2. On the first run it **exports nothing**: it creates the `.env` configuration file next to the executable and shows:

```
A new .env was created next to the executable.
Set EMAIL and PASSWORD (or TOKEN_CLIENT) in it and run again.
Press Enter to close...
```

3. Press **Enter** to close.

The `.env` sits in the same folder as the `.exe`:

```
<folder of the .exe>\.env
```

> 📷 **Image:** save the screenshot at `docs/images/windows/en-US/05-primeira-execucao.png`
> <!-- ![First run creating the .env](images/windows/en-US/05-primeira-execucao.png) -->

Now follow the [Fill in the `.env`](#fill-in-the-env) section and come back to step 4.

### 4. Run the program

Once the `.env` is filled in, double-click `skoob-library-exporter.exe` again. It validates the configuration, logs in and shows the menu:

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

What to do in that menu is in the [usage guide](usage.en-US.md).

> 📷 **Image:** save the screenshot at `docs/images/windows/en-US/08-menu.png`
> <!-- ![Program menu](images/windows/en-US/08-menu.png) -->

---

## Linux

> On Linux the program ships as source code: the `.exe` in the Releases tab is Windows only. Here you download the code, create a virtual environment and run the program with Python.

### 1. Check Python

You need Python **3.9 or newer**, with the `venv` module and `pip`. In the terminal:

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

### 2. Download and extract the program

1. Open <https://github.com/rhobernardi/skoob-library-exporter/releases> and, in the latest release, download **Source code (tar.gz)** — or **Source code (zip)** if you prefer.
2. In the terminal, go to the download folder and extract:

```
cd ~/Downloads
tar -xzf skoob-library-exporter-*.tar.gz
```

If you downloaded the ZIP:

```
cd ~/Downloads
unzip skoob-library-exporter-*.zip
```

3. Move the folder to a permanent place and enter it:

```
mv skoob-library-exporter-* ~/skoob-library-exporter
cd ~/skoob-library-exporter
ls
```

You should see `skoob_exporter.py`, `requirements.txt`, `env-template` and the installation scripts.

> 📷 **Image:** save the screenshot at `docs/images/linux/en-US/03-terminal-extrair.png`
> <!-- ![Extracting in the terminal](images/linux/en-US/03-terminal-extrair.png) -->

### 3. Create the virtual environment and install the dependencies

Inside the project folder:

```
python3 -m venv skoob_export
source skoob_export/bin/activate
pip install -r requirements.txt
```

`source` activates the virtual environment: the prompt starts showing `(skoob_export)` in front. The dependencies live there, isolated from the system Python.

If `python3 -m venv` fails with an `ensurepip` or `venv` error, install the `python3-venv` package (table above) and repeat.

> 📷 **Image:** save the screenshot at `docs/images/linux/en-US/04-terminal-instalacao.png`
> <!-- ![Installing the dependencies](images/linux/en-US/04-terminal-instalacao.png) -->

### 4. Create the `.env` file

```
cp env-template .env
chmod 600 .env
```

`chmod 600` makes the file readable only by you — it holds your credentials.

> 📷 **Image:** save the screenshot at `docs/images/linux/en-US/05-terminal-env.png`
> <!-- ![Creating the .env](images/linux/en-US/05-terminal-env.png) -->

Now follow the [Fill in the `.env`](#fill-in-the-env) section and come back to step 5.

### 5. Run the program

With the virtual environment active, inside the project folder:

```
python3 skoob_exporter.py
```

Or, without activating it, calling its Python directly:

```
./skoob_export/bin/python skoob_exporter.py
```

The program validates the configuration, logs in and shows the menu:

The menu that appears is the same as Windows step 4, with the [same options](usage.en-US.md).

> 📷 **Image:** save the screenshot at `docs/images/linux/en-US/08-menu.png`
> <!-- ![Program menu](images/linux/en-US/08-menu.png) -->

---

## Fill in the `.env`

Open the `.env` in your system's text editor: on Windows, right-click → **Open with** → **Notepad**; on Linux, `nano .env` inside the project folder.

Its initial content is:

```
EMAIL=your_email@email.com
PASSWORD=

TOKEN_CLIENT=

USERID=
SKOOB_USERNAME=
SKOOB_RETRY_INCOMPLETE_DAYS=7
```

Fill in **only** the e-mail and **one** of the two authentication ways.

### Option 1 (simplest and fastest): e-mail + password

```
EMAIL=your-email@example.com
PASSWORD=your-skoob-password
```

With these two lines the program logs in by itself and stores the token in the `.env`. For safety, the password is deleted from that file as soon as the program gets the token; when the token expires, the program asks for the password in the terminal, and what you type there never reaches the disk.

### Option 2 (safest and advanced): e-mail + tokenClient

If you do not feel comfortable putting your password in a file, leave `PASSWORD` as it is and paste the tokenClient:

1. Log in to Skoob in your browser as usual.
2. Press **F12** to open DevTools.
3. Open the **Network** tab.
4. Reload the page and filter by `cookie-name:tokenClient`.
5. Open any request in the list that appears.
6. Under **Headers** → **Request Headers**, find the `Cookie` header.
7. Copy **only the value** (the text starting with `eyJ...` up to the `;`; it is easier to copy the whole value and separate it in a text editor).
8. Paste it after the equals sign, with no spaces and no quotes:

```
TOKEN_CLIENT=eyJhbGciOi...
```

> 📷 **Image:** save the screenshot at `docs/images/windows/en-US/06-env-preenchido.png`
> <!-- ![Filled .env file](images/windows/en-US/06-env-preenchido.png) -->

> 📷 **Image:** save the screenshot at `docs/images/windows/en-US/07-devtools-token.png`
> <!-- ![Token in DevTools](images/windows/en-US/07-devtools-token.png) -->

**Do not fill in** `USERID` or `SKOOB_USERNAME`: the program reads those values from your account on every run and fixes the file by itself.

Save the file and close the editor: **Ctrl + S** in Notepad; in `vim`, `:wq`; in `nano`, **Ctrl + O**, **Enter**, **Ctrl + X**.

With the `.env` filled in, go back to step 4 (Windows) or step 5 (Linux) to open the menu.

---

## If you prefer a single command (Linux)

The project has a script that does Linux steps 1 to 4 at once: it checks Python and Git, clones the repository (or updates an existing clone), creates the virtual environment, copies `env-template` to `.env`, installs the dependencies and starts the program.

It needs **Git** installed and clones the project into `~/skoob-library-exporter` by default:

```
cd ~/Downloads
bash install-linux.sh                          # installs into ~/skoob-library-exporter
bash install-linux.sh ~/tools/skoob            # or into another folder
```

The script does not use `sudo`: if Python 3.9+, the `venv` module or Git is missing, it prints your distribution's install command and stops. After running it, fill in the `.env` (see the section above) and run the program again.

> 📷 **Image:** save the screenshot at `docs/images/linux/en-US/09-install-script.png`
> <!-- ![install-linux.sh running](images/linux/en-US/09-install-script.png) -->

---

## If something fails during installation

| Message / symptom | Likely cause | What to do |
|---|---|---|
| the blue "Windows protected your PC" screen appears | the executable has no digital signature | **More info** → **Run anyway** |
| the file will not open, or disappears | Windows marked the download as blocked | right-click → **Properties** → **Unblock** |
| `python3: command not found` | Python is not installed | install it with your distribution's command (Linux step 1 table) |
| `ensurepip is not available` / `venv` error | the `python3-venv` package is missing | `sudo apt install -y python3-venv` and repeat step 3 |
| `Permission denied` when running the script | the file lost its execute permission | run it with `bash install-linux.sh` |
| `EMAIL is not set in env file` | `EMAIL` is empty in `.env` | fill in `EMAIL` and save |
| `Set EMAIL and PASSWORD ... or paste the TOKEN_CLIENT` | there is no valid password and no token | fill in `PASSWORD` or paste a new `TOKEN_CLIENT` |
| 401 error on login | wrong password | check the password; if the account only signs in with an e-mailed code, use `TOKEN_CLIENT` |
| 404 error on login | e-mail not registered | check the account e-mail |
| the program closes immediately (Windows) | window opened by a double-click elsewhere | open **PowerShell** in the executable folder, run `.\skoob-library-exporter.exe` and read the last message before "Press Enter to close" |

If the installation worked and the error appeared during use, see [Common problems](usage.en-US.md#common-problems) in the usage guide.
