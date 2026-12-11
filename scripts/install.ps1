<#
.SYNOPSIS
    One-command installer for NeDO for Maya Bifrost (zero Administrator rights required).
    - Optionally compiles nedo_amino_ops.dll from source (-BuildFromSource or if DLL is missing)
    - Bootstraps isolated Python 3.12 + PyTorch CUDA + NVIDIA Warp + fTetWild + NeDO weights
    - Registers a Maya module (.mod) so Maya/Bifrost loads Simulation::NeDO automatically.
.PARAMETER BuildFromSource
    Force compiling pack/bin/nedo_amino_ops.dll from source before installing.
.PARAMETER MayaVersion
    Optional target Maya major version (e.g., "2025", "2026", "2027") when building from source.
.PARAMETER BifrostLocation
    Optional explicit path to the Bifrost SDK (auto-detected if omitted).
.PARAMETER SkipRuntime
    Skip Python/PyTorch/Warp runtime setup (useful if pack/runtime/ is already configured).
.PARAMETER SkipMayaMod
    Skip writing %USERPROFILE%\Documents\maya\modules\nedo_bifrost.mod.
#>
param(
    [switch]$BuildFromSource,
    [string]$MayaVersion = "",
    [string]$BifrostLocation = "",
    [switch]$SkipRuntime,
    [switch]$SkipMayaMod
)

$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot
$PackDir = Join-Path $Root "pack"
$DllPath = Join-Path $PackDir "bin\nedo_amino_ops.dll"

Write-Host "===============================================" -ForegroundColor Cyan
Write-Host "  NeDO for Maya Bifrost - Installer" -ForegroundColor Cyan
Write-Host "===============================================`n" -ForegroundColor Cyan

# 1. Build C++ Amino operator if requested or missing
if ($BuildFromSource -or -not (Test-Path $DllPath)) {
    Write-Host "[Step 1/4] Building C++ Bifrost Amino operator..." -ForegroundColor Yellow
    $HasPortableMsvc = Test-Path (Join-Path $Root "tools\msvc\env.json")
    $HasSystemCmake = [bool](Get-Command cmake -ErrorAction SilentlyContinue)
    if (-not $HasPortableMsvc -and -not $HasSystemCmake) {
        Write-Host "           No C++ toolchain detected -> bootstrapping zero-admin portable MSVC + CMake + Ninja..."
        & (Join-Path $PSScriptRoot "setup_portable_toolchain.ps1")
        if ($LASTEXITCODE -ne 0) { throw "Portable toolchain setup failed." }
    }
    $buildArgs = @{}
    if ($MayaVersion) { $buildArgs["MayaVersion"] = $MayaVersion }
    if ($BifrostLocation) { $buildArgs["BifrostLocation"] = $BifrostLocation }
    & (Join-Path $PSScriptRoot "build_pack.ps1") @buildArgs
    if ($LASTEXITCODE -ne 0) { throw "C++ build failed." }
} else {
    Write-Host "[Step 1/4] Prebuilt nedo_amino_ops.dll found -> skipping C++ build." -ForegroundColor Green
}

# 2. Bootstrap portable Python + PyTorch CUDA + Warp + NeDO weights
if (-not $SkipRuntime) {
    $PyExe = Join-Path $PackDir "runtime\python\python.exe"
    $HasNedo = (Test-Path $PyExe) -and (Test-Path (Join-Path $PackDir "runtime\python\Lib\site-packages\nedo\__init__.py"))
    $HasWeights = [bool](Get-ChildItem (Join-Path $PackDir "weights\*.pt") -ErrorAction SilentlyContinue)
    if ($HasNedo -and $HasWeights) {
        Write-Host "[Step 2/4] Portable Python + CUDA + NeDO runtime & weights already present." -ForegroundColor Green
    } else {
        Write-Host "[Step 2/4] Bootstrapping portable Python 3.12 + PyTorch CUDA + NVIDIA Warp + NeDO..." -ForegroundColor Yellow
        & (Join-Path $PSScriptRoot "setup_portable_runtime.ps1")
        if ($LASTEXITCODE -ne 0) { throw "Portable runtime setup failed." }
    }
} else {
    Write-Host "[Step 2/4] Skipping runtime setup (-SkipRuntime)." -ForegroundColor DarkGray
}

# 3. Sync worker Python files into pack/runtime/worker
$SrcWorker = Join-Path $Root "src\worker"
$DstWorker = Join-Path $PackDir "runtime\worker"
if (Test-Path $SrcWorker) {
    Write-Host "[Step 3/4] Syncing worker scripts into pack/runtime/worker/..." -ForegroundColor Yellow
    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $DstWorker) | Out-Null
    if (Test-Path $DstWorker) { Remove-Item $DstWorker -Recurse -Force }
    Copy-Item $SrcWorker $DstWorker -Recurse
} else {
    Write-Host "[Step 3/4] Using bundled worker in pack/runtime/worker/." -ForegroundColor Green
}

# 4. Register Maya module (.mod) so Maya loads BIFROST_LIB_CONFIG_FILES automatically
if (-not $SkipMayaMod) {
    Write-Host "[Step 4/4] Registering Maya Bifrost module (.mod)..." -ForegroundColor Yellow
    $MayaModDir = Join-Path $env:USERPROFILE "Documents\maya\modules"
    New-Item -ItemType Directory -Force -Path $MayaModDir | Out-Null
    $ModFile = Join-Path $MayaModDir "nedo_bifrost.mod"
    $PackPosix = ($PackDir -replace '\\', '/')
    $ModContent = @(
        "+ NeDO_Bifrost 1.0.0 $PackPosix"
        "BIFROST_LIB_CONFIG_FILES +:= nedo_pack_config.json"
    ) -join "`r`n"
    Set-Content -Path $ModFile -Value $ModContent -Encoding ASCII
    Write-Host "           Wrote: $ModFile" -ForegroundColor Green
} else {
    Write-Host "[Step 4/4] Skipping Maya .mod registration (-SkipMayaMod)." -ForegroundColor DarkGray
}

Write-Host "`n===============================================" -ForegroundColor Green
Write-Host "  NeDO for Maya Bifrost installed successfully!" -ForegroundColor Green
Write-Host "  Restart Maya and open any demo in scenes/." -ForegroundColor Green
Write-Host "===============================================" -ForegroundColor Green
