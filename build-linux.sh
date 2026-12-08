#!/usr/bin/env bash
# Builds dist/skoob-library-exporter: Python, the dependencies and env-template in a single ELF file
# The build machine needs Python 3.9+; PyInstaller and the dependencies go into build/venv
# Usage: bash build-linux.sh
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DIST_DIR="$ROOT/dist"
BUILD_DIR="$ROOT/build"
VENV_DIR="$BUILD_DIR/venv"
WORK_DIR="$BUILD_DIR/pyinstaller"
VENV_PYTHON="$VENV_DIR/bin/python"
NAME="skoob-library-exporter"

# Prints the current step so a long build is never silent
step() {
    printf '\n==> %s\n' "$1"
}

# Prints the reason and stops the script
fail() {
    printf '\nERROR: %s\n' "$1" >&2
    exit 1
}

step "Checking the build Python"
BUILD_PYTHON="${PYTHON:-python3}"
command -v "$BUILD_PYTHON" >/dev/null 2>&1 \
    || fail "Python 3.9+ is needed on this machine to build the executable. Install python3 and run again."
"$BUILD_PYTHON" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' \
    || fail "Python 3.9 or newer is required, $("$BUILD_PYTHON" --version 2>&1) was found."
printf '    Found %s\n' "$("$BUILD_PYTHON" --version 2>&1)"

# PyInstaller bundles the interpreter, so the shared library has to exist: a
# system Python built without it fails only in the middle of the build
SHARED_LIB="$("$BUILD_PYTHON" -c 'import os, sysconfig; print(os.path.join(sysconfig.get_config_var("LIBDIR") or "", sysconfig.get_config_var("LDLIBRARY") or ""))')"
if [ ! -f "$SHARED_LIB" ]; then
    PY_MINOR="$("$BUILD_PYTHON" -c 'import sys; print("%d.%d" % sys.version_info[:2])')"
    printf '    Warning: %s was not found, and PyInstaller needs it to bundle the interpreter.\n' "$SHARED_LIB"
    printf '    On Debian and Ubuntu install the shared library first: sudo apt install libpython%s\n' "$PY_MINOR"
fi

step "Preparing the build environment in build/venv"
if [ ! -x "$VENV_PYTHON" ]; then
    "$BUILD_PYTHON" -m venv "$VENV_DIR" \
        || fail "Could not create the virtual environment in $VENV_DIR. On Debian and Ubuntu install python3-venv."
fi
"$VENV_PYTHON" -m pip install --quiet --upgrade pip || fail "pip install failed, check the output above."
"$VENV_PYTHON" -m pip install --quiet -r "$ROOT/requirements.txt" pyinstaller \
    || fail "pip install failed, check the output above."

step "Building dist/$NAME with PyInstaller"
mkdir -p "$DIST_DIR"
# On POSIX the --add-data separator is ':', not the ';' that PyInstaller wants on Windows
# The destination is a folder name: PyInstaller copies the CONTENT of the source folder into
# it, so web/ has to be kept as a web/ subfolder or the front is not found
"$VENV_PYTHON" -m PyInstaller --noconfirm --clean --onefile --console --name "$NAME" \
    --add-data "$ROOT/env-template:." \
    --add-data "$ROOT/web:web" \
    --exclude-module playwright --exclude-module greenlet --exclude-module pyee \
    --distpath "$DIST_DIR" --workpath "$WORK_DIR" --specpath "$BUILD_DIR" \
    "$ROOT/skoob_exporter.py" \
    || fail "PyInstaller failed, check the output above."

BINARY="$DIST_DIR/$NAME"
[ -f "$BINARY" ] || fail "PyInstaller did not create $BINARY."
chmod +x "$BINARY"
step "Done: $BINARY ($(du -h "$BINARY" | cut -f1))"
printf '    The first run creates .env next to the executable.\n'
