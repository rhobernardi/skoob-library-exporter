# Installs and runs the Skoob library exporter from this folder
# Usage: right-click this file -> "Run with PowerShell", or:
#    powershell -ExecutionPolicy Bypass -File install-windows.ps1
$ErrorActionPreference = "Stop"
$ProjectPath = $PSScriptRoot
$VenvName = "skoob_export"
$MinPython = [version]"3.9"
$PythonDownload = "https://www.python.org/downloads/windows/"

# Prints the current step so a long install is never silent
function Write-Step([string]$Message) {
    Write-Host ""
    Write-Host "==> $Message" -ForegroundColor Cyan
}

# Prints the reason and stops the script
function Fail([string]$Message) {
    Write-Host ""
    Write-Host "ERROR: $Message" -ForegroundColor Red
    Read-Host "Press Enter to close"
    exit 1
}

# Removes the internet mark of a file downloaded by the browser, which blocks scripts
if (Get-Item $PSCommandPath -Stream Zone.Identifier -ErrorAction SilentlyContinue) {
    Unblock-File -Path $PSCommandPath -ErrorAction SilentlyContinue
}

if (-not (Test-Path (Join-Path $ProjectPath "skoob_exporter.py"))) {
    Fail "skoob_exporter.py was not found next to this script. Extract the whole ZIP and run the script from inside the folder."
}

# Reloads PATH from the registry: a Python installed in this session is not there yet
function Update-PathFromRegistry {
    $machinePath = [Environment]::GetEnvironmentVariable("Path", "Machine")
    $userPath = [Environment]::GetEnvironmentVariable("Path", "User")
    $env:Path = "$machinePath;$userPath"
}

# Returns @{ Exe; Version } of a Python 3.9+ or $null, checking the usual install folders too
function Find-Python {
    Update-PathFromRegistry
    $candidates = @()
    foreach ($name in @("py", "python", "python3")) {
        if (Get-Command $name -ErrorAction SilentlyContinue) { $candidates += $name }
    }
    $installFolders = @(
        (Join-Path $env:LOCALAPPDATA "Programs\Python\Python3*\python.exe"),
        "C:\Program Files\Python3*\python.exe",
        "C:\Python3*\python.exe"
    )
    $candidates += Get-ChildItem -Path $installFolders -ErrorAction SilentlyContinue |
        Sort-Object FullName -Descending |
        ForEach-Object { $_.FullName }
    foreach ($candidate in $candidates) {
        try {
            $raw = & $candidate -c "import sys; print('.'.join(map(str, sys.version_info[:3])))" 2>$null
            if (-not $raw) { continue }
            $version = [version]$raw.Trim()
            if ($version -ge $MinPython) { return @{ Exe = $candidate; Version = $version } }
        } catch {
            continue
        }
    }
    return $null
}

# Installs Python with winget, or opens the download page and waits for the user
function Install-Python {
    if (Get-Command winget -ErrorAction SilentlyContinue) {
        Write-Host "    Running: winget install --exact --id Python.Python.3.12 --silent"
        winget install --exact --id Python.Python.3.12 --accept-source-agreements --accept-package-agreements --silent
        if ($LASTEXITCODE -ne 0) {
            Write-Host "    winget could not install it, install Python $MinPython+ from $PythonDownload"
        }
    } else {
        Write-Host "    winget is not available here, install Python $MinPython+ from $PythonDownload"
        Write-Host "    Keep the 'Add python.exe to PATH' box checked during the installation"
        Start-Process $PythonDownload
        Read-Host "    Press Enter after the installation finishes"
    }
    Read-Host "    Press Enter to look for Python again"
}

Write-Step "Checking Python $MinPython or newer"
$python = Find-Python
if (-not $python) {
    Write-Host "    Not found"
    for ($attempt = 1; $attempt -le 2 -and -not $python; $attempt++) {
        Install-Python
        $python = Find-Python
    }
    if (-not $python) {
        Fail "Python $MinPython or newer is still missing. Install it from $PythonDownload and run this script again."
    }
}
Write-Host "    Found Python $($python.Version) ($($python.Exe))"

$VenvPath = Join-Path $ProjectPath $VenvName
$VenvPython = Join-Path $VenvPath "Scripts\python.exe"
if (Test-Path $VenvPython) {
    Write-Step "Reusing the virtual environment in $VenvName"
} else {
    Write-Step "Creating the virtual environment in $VenvName"
    & $python.Exe -m venv $VenvPath
    if ($LASTEXITCODE -ne 0 -or -not (Test-Path $VenvPython)) {
        Fail "Could not create the virtual environment in $VenvPath."
    }
}

$EnvFile = Join-Path $ProjectPath ".env"
if (Test-Path $EnvFile) {
    Write-Step "Keeping the existing .env"
} else {
    Write-Step "Creating .env from env-template"
    Copy-Item (Join-Path $ProjectPath "env-template") $EnvFile
}

Write-Step "Installing the dependencies from requirements.txt"
& $VenvPython -m pip install --upgrade pip --quiet
& $VenvPython -m pip install -r (Join-Path $ProjectPath "requirements.txt")
if ($LASTEXITCODE -ne 0) { Fail "pip install failed, check the output above." }

Write-Host ""
Write-Host "Optional: only for SKOOB_BROWSER_FALLBACK=true, download the browser with:"
Write-Host "    `"$VenvPython`" -m playwright install chromium"

Write-Step "Fill EMAIL and PASSWORD (or TOKEN_CLIENT) in $EnvFile"
Start-Process notepad.exe $EnvFile
Read-Host "Press Enter when .env is ready to start the exporter"

Set-Location $ProjectPath
& $VenvPython (Join-Path $ProjectPath "skoob_exporter.py")
