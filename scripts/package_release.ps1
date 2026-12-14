<#
.SYNOPSIS
    Packages a clean, lightweight GitHub Release zip containing the prebuilt C++ Amino DLL,
    Bifrost JSON compounds, docs, worker scripts, demo scenes, and one-command installer.
.PARAMETER Version
    Release version tag (e.g., "1.0.0").
.PARAMETER MayaTag
    Target Maya version label for the archive filename (e.g., "Maya2027").
#>
param(
    [string]$Version = "1.0.0",
    [string]$MayaTag = "Maya2027.2-Bifrost3.2.0.8"
)

$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot
$DllPath = Join-Path $Root "pack\bin\nedo_amino_ops.dll"
if (-not (Test-Path $DllPath)) {
    throw "Prebuilt DLL not found at $DllPath. Run scripts\build_pack.ps1 first."
}

$DistDir = Join-Path $Root "dist"
$StageName = "NeDO-Bifrost-v$Version-$MayaTag-win64"
$StageDir = Join-Path $DistDir $StageName
$ZipPath = Join-Path $DistDir "$StageName.zip"

if (Test-Path $StageDir) { Remove-Item $StageDir -Recurse -Force }
if (Test-Path $ZipPath) { Remove-Item $ZipPath -Force }
New-Item -ItemType Directory -Force -Path $StageDir | Out-Null

# 1. Pack (binary DLL, Bifrost JSON compounds, docs, config)
$StagePack = Join-Path $StageDir "pack"
New-Item -ItemType Directory -Force -Path (Join-Path $StagePack "bin") | Out-Null
Copy-Item $DllPath (Join-Path $StagePack "bin\nedo_amino_ops.dll")
Copy-Item (Join-Path $Root "pack\json") (Join-Path $StagePack "json") -Recurse
Copy-Item (Join-Path $Root "pack\docs") (Join-Path $StagePack "docs") -Recurse
if (Test-Path (Join-Path $Root "pack\scripts")) {
    Copy-Item (Join-Path $Root "pack\scripts") (Join-Path $StagePack "scripts") -Recurse
}
Copy-Item (Join-Path $Root "pack\nedo_pack_config.json") $StagePack
Copy-Item (Join-Path $Root "pack\nedo_bifrost.mod") $StagePack

# 2. Worker Python source
$StageWorker = Join-Path $StageDir "src\worker"
New-Item -ItemType Directory -Force -Path (Split-Path -Parent $StageWorker) | Out-Null
Copy-Item (Join-Path $Root "src\worker") $StageWorker -Recurse
Get-ChildItem $StageWorker -Recurse -Filter "__pycache__" | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue

# 3. Installer & runtime bootstrap scripts
$StageScripts = Join-Path $StageDir "scripts"
New-Item -ItemType Directory -Force -Path $StageScripts | Out-Null
foreach ($s in @("install.ps1", "uninstall.ps1", "setup_portable_runtime.ps1")) {
    $src = Join-Path $Root "scripts\$s"
    if (Test-Path $src) { Copy-Item $src $StageScripts }
}

# 4. Curated 16-scene demo suite (+ relative Alembic cache for demo 12)
$StageScenes = Join-Path $StageDir "scenes"
New-Item -ItemType Directory -Force -Path $StageScenes | Out-Null
Get-ChildItem (Join-Path $Root "scenes\[0-9][0-9]_*.ma") -ErrorAction SilentlyContinue | ForEach-Object {
    Copy-Item $_.FullName $StageScenes
}
$TwoLayersAbc = Join-Path $Root "scenes\cache\two_layers_body.abc"
if (Test-Path $TwoLayersAbc) {
    $StageCache = Join-Path $StageScenes "cache"
    New-Item -ItemType Directory -Force -Path $StageCache | Out-Null
    Copy-Item $TwoLayersAbc $StageCache
}

# 5. Docs, Illustrated Node Reference, Changelog & License
foreach ($f in @("README.md", "CHANGELOG.md", "LICENSE")) {
    $src = Join-Path $Root $f
    if (Test-Path $src) { Copy-Item $src $StageDir }
}
$DocsSrc = Join-Path $Root "docs"
if (Test-Path $DocsSrc) {
    Copy-Item $DocsSrc (Join-Path $StageDir "docs") -Recurse
}

Write-Host "Compressing release archive: $ZipPath"
Compress-Archive -Path $StageDir -DestinationPath $ZipPath -CompressionLevel Optimal
Remove-Item $StageDir -Recurse -Force

$zipInfo = Get-Item $ZipPath
Write-Host ("Release package ready: {0} ({1:N2} MB)" -f $zipInfo.FullName, ($zipInfo.Length / 1MB)) -ForegroundColor Green
