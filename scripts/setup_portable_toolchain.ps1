<#
.SYNOPSIS
    Zero-admin portable C++ build toolchain setup (CMake, Ninja, MSVC v143 + Windows SDK)
    extracted cleanly into tools/ (excluded from artist distribution).
#>
$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot
$ToolsDir = Join-Path $Root "tools"
$CmakeDir = Join-Path $ToolsDir "cmake"
$NinjaDir = Join-Path $ToolsDir "ninja"
$MsvcDir = Join-Path $ToolsDir "msvc"

New-Item -ItemType Directory -Force -Path $ToolsDir | Out-Null

# 1. Portable CMake
$CmakeExe = Get-ChildItem $CmakeDir -Recurse -Filter "cmake.exe" -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty FullName
if (-not $CmakeExe) {
    Write-Host "[1/3] Downloading portable CMake 3.31.6..."
    $cmakeZip = Join-Path $ToolsDir "cmake.zip"
    Invoke-WebRequest -Uri "https://github.com/Kitware/CMake/releases/download/v3.31.6/cmake-3.31.6-windows-x86_64.zip" -OutFile $cmakeZip -UseBasicParsing
    Expand-Archive -Path $cmakeZip -DestinationPath $CmakeDir -Force
    Remove-Item $cmakeZip -Force
    $CmakeExe = Get-ChildItem $CmakeDir -Recurse -Filter "cmake.exe" | Select-Object -First 1 -ExpandProperty FullName
}
Write-Host "[1/3] CMake ready: $CmakeExe"

# 2. Portable Ninja
$NinjaExe = Join-Path $NinjaDir "ninja.exe"
if (-not (Test-Path $NinjaExe)) {
    Write-Host "[2/3] Downloading portable Ninja 1.12.1..."
    $ninjaZip = Join-Path $ToolsDir "ninja.zip"
    New-Item -ItemType Directory -Force -Path $NinjaDir | Out-Null
    Invoke-WebRequest -Uri "https://github.com/ninja-build/ninja/releases/download/v1.12.1/ninja-win.zip" -OutFile $ninjaZip -UseBasicParsing
    Expand-Archive -Path $ninjaZip -DestinationPath $NinjaDir -Force
    Remove-Item $ninjaZip -Force
}
Write-Host "[2/3] Ninja ready: $NinjaExe"

# 3. Portable MSVC v143 + Windows SDK (zero admin)
$MsvcEnvJson = Join-Path $MsvcDir "env.json"
if (-not (Test-Path $MsvcEnvJson)) {
    Write-Host "[3/3] Fetching portable MSVC v143 + Windows SDK..."
    python (Join-Path $PSScriptRoot "fetch_portable_msvc.py") $MsvcDir
    if ($LASTEXITCODE -ne 0) { throw "fetch_portable_msvc.py failed" }
}
$envData = Get-Content $MsvcEnvJson -Raw | ConvertFrom-Json
Write-Host "[3/3] MSVC ready: $($envData.msvc_bin)\cl.exe (SDK $($envData.sdk_ver))"
