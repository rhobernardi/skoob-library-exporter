#!/usr/bin/env bash
# Clones the project, installs the dependencies and runs the Skoob library exporter
# Usage: bash install-linux.sh [folder]
set -euo pipefail

REPO_URL="https://github.com/rhobernardi/skoob-library-exporter.git"
DEFAULT_PATH="$HOME/skoob-library-exporter"
MIN_PYTHON="3.9"
VENV_NAME="skoob_export"
PROJECT_PATH="${1:-$DEFAULT_PATH}"
VENV_PYTHON="$PROJECT_PATH/$VENV_NAME/bin/python"

# Prints the current step so a long install is never silent
step() {
    printf '\n==> %s\n' "$1"
}

# Prints the reason and stops the script
fail() {
    printf '\nERROR: %s\n' "$1" >&2
    exit 1
}

# Prints the command that installs Python and the venv module on the detected distribution
print_python_install() {
    if command -v apt-get >/dev/null 2>&1; then
        echo "    sudo apt update && sudo apt install -y python3 python3-venv python3-pip"
    elif command -v dnf >/dev/null 2>&1; then
        echo "    sudo dnf install -y python3 python3-pip"
    elif command -v pacman >/dev/null 2>&1; then
        echo "    sudo pacman -S --needed python"
    elif command -v zypper >/dev/null 2>&1; then
        echo "    sudo zypper install python3 python3-pip"
    else
        echo "    install Python ${MIN_PYTHON} or newer with your distribution package manager"
    fi
}

step "Checking Python ${MIN_PYTHON} or newer"
if ! command -v python3 >/dev/null 2>&1; then
    echo "    python3 was not found. Install it with:"
    print_python_install
    fail "Python ${MIN_PYTHON} or newer is missing, install it and run this script again."
fi
if ! python3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)" 2>/dev/null; then
    fail "Python $(python3 --version 2>&1) is too old, install ${MIN_PYTHON} or newer and run this script again."
fi
printf '    Found %s\n' "$(python3 --version 2>&1)"

step "Checking git"
if ! command -v git >/dev/null 2>&1; then
    if command -v apt-get >/dev/null 2>&1; then
        echo "    Install it with: sudo apt install -y git"
    fi
    fail "git is missing, install it and run this script again."
fi

step "Getting the project in $PROJECT_PATH"
if [ -d "$PROJECT_PATH/.git" ]; then
    git -C "$PROJECT_PATH" pull --ff-only
elif [ -d "$PROJECT_PATH" ] && [ -n "$(ls -A "$PROJECT_PATH" 2>/dev/null)" ]; then
    fail "$PROJECT_PATH already exists and is not a clone of this project, pass another folder: bash install-linux.sh <folder>"
else
    mkdir -p "$(dirname "$PROJECT_PATH")"
    git clone "$REPO_URL" "$PROJECT_PATH"
fi

if [ -x "$VENV_PYTHON" ]; then
    step "Reusing the virtual environment in $VENV_NAME"
else
    step "Creating the virtual environment in $VENV_NAME"
    if ! python3 -m venv "$PROJECT_PATH/$VENV_NAME" 2>/dev/null; then
        echo "    The venv module is missing. Install it with:"
        if command -v apt-get >/dev/null 2>&1; then
            echo "    sudo apt install -y python3-venv"
        else
            print_python_install
        fi
        fail "Could not create the virtual environment in $PROJECT_PATH/$VENV_NAME."
    fi
fi

if [ -f "$PROJECT_PATH/.env" ]; then
    step "Keeping the existing .env"
else
    step "Creating .env from env-template"
    cp "$PROJECT_PATH/env-template" "$PROJECT_PATH/.env"
fi

step "Installing the dependencies from requirements.txt"
"$VENV_PYTHON" -m pip install --upgrade pip --quiet
"$VENV_PYTHON" -m pip install -r "$PROJECT_PATH/requirements.txt"

printf '\nOptional: only for SKOOB_BROWSER_FALLBACK=true, download the browser with:\n'
printf '    "%s" -m playwright install chromium\n' "$VENV_PYTHON"

step "Fill EMAIL and PASSWORD (or TOKEN_CLIENT) in $PROJECT_PATH/.env"
read -r -p "Press Enter when .env is ready to start the exporter... " _ || true

cd "$PROJECT_PATH"
"$VENV_PYTHON" "$PROJECT_PATH/skoob_exporter.py"
