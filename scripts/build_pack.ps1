<#
.SYNOPSIS
    Configures and compiles nedo_amino_ops.dll + Amino JSON metadata using either the
    zero-admin portable toolchain (tools/) or system Visual Studio + CMake, and syncs
    the Python worker into pack/runtime/worker/.
.PARAMETER MayaVersion
    Optional target Maya major version (e.g., "2025", "2026", "2027") when multiple
    Maya / Bifrost installations exist on the machine.
.PARAMETER BifrostLocation
    Optional explicit path to the target Bifrost SDK root (overrides -MayaVersion).
    If both are omitted, auto-detects the latest installed Autodesk Bifrost SDK under
    C:\Program Files\Autodesk\Bifrost\.
#>
param(
    [string]$MayaVersion = "",
    [string]$BifrostLocation = ""
)

$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot
$ToolsDir = Join-Path $Root "tools"
$BuildDir = Join-Path $Root "build"

# 1. Auto-detect Bifrost SDK if not explicitly provided
if (-not $BifrostLocation) {
    $searchPattern = if ($MayaVersion) {
        "C:\Program Files\Autodesk\Bifrost\Maya$MayaVersion\*\bifrost"
    } else {
        "C:\Program Files\Autodesk\Bifrost\Maya*\*\bifrost"
    }
    $candidates = @(Get-ChildItem $searchPattern -Directory -ErrorAction SilentlyContinue |
        Where-Object { Test-Path (Join-Path $_.FullName "sdk\include") } |
        Sort-Object FullName -Descending)
    if ($candidates.Count -gt 0) {
        if ($candidates.Count -gt 1) {
            Write-Host "Detected multiple Bifrost SDKs:" -ForegroundColor DarkGray
            foreach ($c in $candidates) { Write-Host "  - $($c.FullName)" -ForegroundColor DarkGray }
            Write-Host "Using latest: $($candidates[0].FullName) (pass -MayaVersion or -BifrostLocation to pick another)`n" -ForegroundColor DarkGray
        }
        $BifrostLocation = $candidates[0].FullName
    } else {
        $hint = if ($MayaVersion) { "for Maya $MayaVersion " } else { "" }
        throw "Could not auto-detect Autodesk Bifrost SDK ${hint}under C:\Program Files\Autodesk\Bifrost\. Install the Bifrost Extension for Maya or pass -BifrostLocation explicitly."
    }
}
if (-not (Test-Path (Join-Path $BifrostLocation "sdk\include"))) {
    throw "Bifrost SDK headers not found at: $BifrostLocation\sdk\include"
}

$MsvcEnvJson = Join-Path $ToolsDir "msvc\env.json"
$UsePortable = Test-Path $MsvcEnvJson

if ($UsePortable) {
    $envData = Get-Content $MsvcEnvJson -Raw | ConvertFrom-Json
    $CmakeExe = Get-ChildItem (Join-Path $ToolsDir "cmake") -Recurse -Filter "cmake.exe" | Select-Object -First 1 -ExpandProperty FullName
    $NinjaExe = Join-Path $ToolsDir "ninja\ninja.exe"

    $env:PATH = "$($envData.msvc_bin);$($envData.sdk_bin);$(Split-Path -Parent $CmakeExe);$(Split-Path -Parent $NinjaExe);$env:PATH"
    $env:INCLUDE = "$($envData.msvc_include);" + ($envData.sdk_include -join ";")
    $env:LIB = "$($envData.msvc_lib);" + ($envData.sdk_lib -join ";")

    Write-Host "[1/3] Configuring CMake (portable MSVC + Ninja) for Bifrost at: $BifrostLocation"
    if (Test-Path $BuildDir) { Remove-Item $BuildDir -Recurse -Force }
    & $CmakeExe -S $Root -B $BuildDir -G Ninja `
        -DCMAKE_BUILD_TYPE=Release `
        -DCMAKE_C_COMPILER="$($envData.msvc_bin)\cl.exe" `
        -DCMAKE_CXX_COMPILER="$($envData.msvc_bin)\cl.exe" `
        -DCMAKE_LINKER="$($envData.msvc_bin)\link.exe" `
        -DCMAKE_MAKE_PROGRAM="$NinjaExe" `
        -DCMAKE_EXE_LINKER_FLAGS="/MANIFEST:NO" `
        -DCMAKE_SHARED_LINKER_FLAGS="/MANIFEST:NO" `
        -DCMAKE_MODULE_LINKER_FLAGS="/MANIFEST:NO" `
        -DBIFROST_LOCATION="$($BifrostLocation -replace '\\', '/')"
    if ($LASTEXITCODE -ne 0) { throw "CMake configure failed" }

    Write-Host "[2/3] Building nedo_amino_ops.dll..."
    & $CmakeExe --build $BuildDir --target nedo_amino_ops
    if ($LASTEXITCODE -ne 0) { throw "CMake build failed" }
} else {
    $CmakeCmd = Get-Command cmake -ErrorAction SilentlyContinue
    if (-not $CmakeCmd) {
        throw "Neither portable toolchain (tools/msvc/env.json) nor system cmake was found. Run scripts\setup_portable_toolchain.ps1 first."
    }
    Write-Host "[1/3] Configuring CMake (system Visual Studio) for Bifrost at: $BifrostLocation"
    if (Test-Path $BuildDir) { Remove-Item $BuildDir -Recurse -Force }
    & $CmakeCmd.Source -S $Root -B $BuildDir -A x64 `
        -DBIFROST_LOCATION="$($BifrostLocation -replace '\\', '/')"
    if ($LASTEXITCODE -ne 0) { throw "CMake configure failed" }

    Write-Host "[2/3] Building nedo_amino_ops.dll (Release)..."
    & $CmakeCmd.Source --build $BuildDir --config Release --target nedo_amino_ops
    if ($LASTEXITCODE -ne 0) { throw "CMake build failed" }
}

Write-Host "[3/3] Syncing worker Python package into pack/runtime/worker/..."
$WorkerDst = Join-Path $Root "pack\runtime\worker"
New-Item -ItemType Directory -Force -Path (Split-Path -Parent $WorkerDst) | Out-Null
if (Test-Path $WorkerDst) { Remove-Item $WorkerDst -Recurse -Force }
Copy-Item (Join-Path $Root "src\worker") $WorkerDst -Recurse

Write-Host "`nBuild succeeded!"
Get-ChildItem (Join-Path $Root "pack\bin\nedo_amino_ops.dll") | Select-Object FullName, Length
