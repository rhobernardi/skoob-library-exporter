# Builds dist\skoob-library-exporter.exe: Python, the dependencies and env-template in a single executable
# The build machine needs Python 3.9+; PyInstaller and the dependencies go into build\venv
# Usage: powershell -ExecutionPolicy Bypass -File build-exe.ps1
$ErrorActionPreference = "Stop"

$Root = $PSScriptRoot
$DistDir = Join-Path $Root "dist"
$BuildDir = Join-Path $Root "build"
$VenvDir = Join-Path $BuildDir "venv"
$WorkDir = Join-Path $BuildDir "pyinstaller"
$VenvPython = Join-Path $VenvDir "Scripts\python.exe"

# Prints the current step so a long build is never silent
function Write-Step([string]$Message) {
    Write-Host ""
    Write-Host "==> $Message" -ForegroundColor Cyan
}

# Prints the reason and stops the script
function Fail([string]$Message) {
    Write-Host ""
    Write-Host "ERROR: $Message" -ForegroundColor Red
    exit 1
}

# Returns the Python of the build machine, which creates the build environment
function Get-BuildPython {
    foreach ($candidate in @("py", "python", "python3")) {
        $command = Get-Command $candidate -ErrorAction SilentlyContinue
        if ($command) { return $candidate }
    }
    return $null
}

Write-Step "Checking the build Python"
$BuildPython = Get-BuildPython
if (-not $BuildPython) {
    Fail "Python 3.9+ is needed on this machine to build the executable."
}
Write-Host "    Found $BuildPython"

Write-Step "Preparing the build environment in build\venv"
if (-not (Test-Path $VenvPython)) {
    & $BuildPython -m venv $VenvDir
    if ($LASTEXITCODE -ne 0 -or -not (Test-Path $VenvPython)) {
        Fail "Could not create the virtual environment in $VenvDir."
    }
}
& $VenvPython -m pip install --quiet --upgrade pip
& $VenvPython -m pip install --quiet -r (Join-Path $Root "requirements.txt") pyinstaller
if ($LASTEXITCODE -ne 0) {
    Fail "pip install failed, check the output above."
}

Write-Step "Building dist\skoob-library-exporter.exe with PyInstaller"
New-Item -ItemType Directory -Path $DistDir -Force | Out-Null
# The destination of --add-data is a folder name: PyInstaller copies the CONTENT of the source
# folder into it, so web/ has to be kept as a web/ subfolder or the front is not found
$Separator = [System.IO.Path]::PathSeparator
& $VenvPython -m PyInstaller --noconfirm --clean --onefile --console --name "skoob-library-exporter" `
    --add-data "$Root\env-template$Separator." `
    --add-data "$Root\web${Separator}web" `
    --exclude-module playwright --exclude-module greenlet --exclude-module pyee `
    --distpath $DistDir --workpath $WorkDir --specpath $BuildDir `
    (Join-Path $Root "skoob_exporter.py")
if ($LASTEXITCODE -ne 0) {
    Fail "PyInstaller failed, check the output above."
}

$ExePath = Join-Path $DistDir "skoob-library-exporter.exe"
if (-not (Test-Path $ExePath)) {
    Fail "PyInstaller did not create $ExePath."
}
$SizeMb = [math]::Round((Get-Item $ExePath).Length / 1MB, 1)
Write-Step "Done: $ExePath ($SizeMb MB)"
Write-Host "    The first run creates .env next to the executable."
