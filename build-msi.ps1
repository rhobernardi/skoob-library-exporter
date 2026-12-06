# Builds dist\SkoobLibraryExporter-<version>-x64.msi around dist\skoob-library-exporter.exe
# Usage: powershell -ExecutionPolicy Bypass -File build-msi.ps1 [-Version 1.0.0]
param(
    [string]$Version = "1.0.0"
)
$ErrorActionPreference = "Stop"

$Root = $PSScriptRoot
$InstallerDir = Join-Path $Root "installer"
$Payload = Join-Path $InstallerDir "payload"
$DistDir = Join-Path $Root "dist"
$ExePath = Join-Path $DistDir "skoob-library-exporter.exe"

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

Write-Step "Checking the executable"
if (-not (Test-Path $ExePath)) {
    Write-Host "    dist\skoob-library-exporter.exe is missing, building it first"
    & (Join-Path $Root "build-exe.ps1")
    if ($LASTEXITCODE -ne 0 -or -not (Test-Path $ExePath)) {
        Fail "build-exe.ps1 did not create $ExePath."
    }
}
Write-Host "    Found $ExePath"

Write-Step "Checking the WiX toolset"
if (-not (Get-Command wix -ErrorAction SilentlyContinue)) {
    if (-not (Get-Command dotnet -ErrorAction SilentlyContinue)) {
        Fail "The WiX toolset is missing. Install the .NET SDK, then run: dotnet tool install --global wix --version 5.*"
    }
    Write-Host "    Installing the WiX toolset with dotnet"
    & dotnet tool install --global wix --version 5.*
    $ENV:Path = "$ENV:Path;$ENV:USERPROFILE\.dotnet\tools"
    if (-not (Get-Command wix -ErrorAction SilentlyContinue)) {
        Fail "wix is still not available, open a new terminal after: dotnet tool install --global wix --version 5.*"
    }
}

Write-Step "Preparing the payload in installer\payload"
if (Test-Path $Payload) { Remove-Item $Payload -Recurse -Force }
New-Item -ItemType Directory -Path $Payload | Out-Null
Copy-Item $ExePath $Payload

Write-Step "Building the MSI with WiX"
New-Item -ItemType Directory -Path $DistDir -Force | Out-Null
$MsiPath = Join-Path $DistDir "SkoobLibraryExporter-$Version-x64.msi"
& wix build (Join-Path $InstallerDir "Product.wxs") -arch x64 -d "ProductVersion=$Version" -o $MsiPath
if ($LASTEXITCODE -ne 0 -or -not (Test-Path $MsiPath)) {
    Fail "wix build failed, check the output above."
}

$SizeMb = [math]::Round((Get-Item $MsiPath).Length / 1MB, 1)
Write-Step "Done: $MsiPath ($SizeMb MB)"
Write-Host "    Per-user install, no administrator needed."
