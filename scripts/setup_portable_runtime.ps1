<#
.SYNOPSIS
    Bootstraps a 100% self-contained, relocatable portable Python 3.12 + PyTorch CUDA + NVIDIA Warp
    runtime inside pack/runtime/python/ and clones upstream zhojyu/nedo into third_party/nedo.
#>
$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot
$RuntimeDir = Join-Path $Root "pack\runtime"
$PyDir = Join-Path $RuntimeDir "python"
$PyExe = Join-Path $PyDir "python.exe"
$ThirdPartyNedo = Join-Path $Root "third_party\nedo"
$NedoUpstreamCommit = "7fdfb8c074c44d8257089f992e37cb431ed58933"
$WeightsDir = Join-Path $Root "pack\weights"
$WarpCacheDir = Join-Path $RuntimeDir ".warp_cache"

New-Item -ItemType Directory -Force -Path $RuntimeDir, $WeightsDir, $WarpCacheDir | Out-Null

# 1. Clone or sync upstream zhojyu/nedo to pinned commit
if (-not (Test-Path (Join-Path $ThirdPartyNedo "nedo\__init__.py"))) {
    Write-Host "[1/4] Cloning upstream zhojyu/nedo (pinned to $($NedoUpstreamCommit.Substring(0,8)))..."
    New-Item -ItemType Directory -Force -Path $ThirdPartyNedo | Out-Null
    git -C $ThirdPartyNedo init -q
    git -C $ThirdPartyNedo remote add origin https://github.com/zhojyu/nedo.git
    git -C $ThirdPartyNedo fetch --depth 1 origin $NedoUpstreamCommit
    if ($LASTEXITCODE -ne 0) { throw "git fetch zhojyu/nedo ($NedoUpstreamCommit) failed" }
    git -C $ThirdPartyNedo checkout --force $NedoUpstreamCommit
    if ($LASTEXITCODE -ne 0) { throw "git checkout zhojyu/nedo ($NedoUpstreamCommit) failed" }
} else {
    $curSha = (git -C $ThirdPartyNedo rev-parse HEAD 2>$null).Trim()
    if ($curSha -ne $NedoUpstreamCommit) {
        Write-Host "[1/4] Updating upstream third_party/nedo ($($curSha.Substring(0,[Math]::Min(8,$curSha.Length))) -> $($NedoUpstreamCommit.Substring(0,8)))..."
        git -C $ThirdPartyNedo fetch --depth 1 origin $NedoUpstreamCommit
        if ($LASTEXITCODE -ne 0) { throw "git fetch zhojyu/nedo ($NedoUpstreamCommit) failed" }
        git -C $ThirdPartyNedo checkout --force $NedoUpstreamCommit
        if ($LASTEXITCODE -ne 0) { throw "git checkout zhojyu/nedo ($NedoUpstreamCommit) failed" }
    } else {
        Write-Host "[1/4] Upstream third_party/nedo already at pinned commit $($NedoUpstreamCommit.Substring(0,8))."
    }
}

# Copy pretrained checkpoints into pack/weights/
Get-ChildItem (Join-Path $ThirdPartyNedo "checkpoints\*.pt") -ErrorAction SilentlyContinue | ForEach-Object {
    $dst = Join-Path $WeightsDir $_.Name
    if (-not (Test-Path $dst)) {
        Copy-Item $_.FullName $dst
        Write-Host "      Copied checkpoint: $($_.Name)"
    }
}

# 2. Download standalone relocatable Python 3.12 (astral-sh/python-build-standalone)
if (-not (Test-Path $PyExe)) {
    Write-Host "[2/4] Fetching latest portable Python 3.12 (python-build-standalone)..."
    $release = Invoke-RestMethod -Uri "https://api.github.com/repos/astral-sh/python-build-standalone/releases/latest" -Headers @{"User-Agent"="NeDO-Bifrost"}
    $asset = $release.assets | Where-Object {
        $_.name -match "^cpython-3\.12\.\d+\+\d+-x86_64-pc-windows-msvc-install_only_stripped\.tar\.gz$"
    } | Select-Object -First 1
    if (-not $asset) {
        $asset = $release.assets | Where-Object {
            $_.name -match "^cpython-3\.12\.\d+\+\d+-x86_64-pc-windows-msvc-install_only\.tar\.gz$"
        } | Select-Object -First 1
    }
    if (-not $asset) { throw "Could not locate Python 3.12 Windows x64 standalone release asset." }

    $archive = Join-Path $RuntimeDir $asset.name
    Write-Host "      Downloading $($asset.name)..."
    Invoke-WebRequest -Uri $asset.browser_download_url -OutFile $archive -UseBasicParsing
    Write-Host "      Extracting to $RuntimeDir..."
    tar -xzf $archive -C $RuntimeDir
    if ($LASTEXITCODE -ne 0) { throw "Failed to extract $archive" }
    Remove-Item $archive -Force
} else {
    Write-Host "[2/4] Portable Python already present at $PyExe"
}

# 3. Install PyTorch CUDA 12.6 + NVIDIA Warp + scientific dependencies directly into portable Python
Write-Host "[3/4] Installing PyTorch (CUDA 12.6), NVIDIA Warp, NumPy, SciPy, PyYAML..."
& $PyExe -m pip install --upgrade pip --no-warn-script-location
if ($LASTEXITCODE -ne 0) { throw "pip upgrade failed" }

& $PyExe -m pip install --no-warn-script-location `
    torch --index-url https://download.pytorch.org/whl/cu126
if ($LASTEXITCODE -ne 0) { throw "PyTorch CUDA install failed" }

& $PyExe -m pip install --no-warn-script-location `
    warp-lang numpy scipy PyYAML trimesh pytetwild
if ($LASTEXITCODE -ne 0) { throw "Warp / scientific deps install failed" }

# Optional: try triton-windows for fused kernels (non-fatal if unavailable; win_compat.py provides CUDA fallback)
Write-Host "      Attempting optional triton-windows install..."
& $PyExe -m pip install --no-warn-script-location triton-windows 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "      triton-windows skipped (PyTorch CUDA fallback will be used)."
}

# 4. Copy nedo package + worker into portable site-packages (relocatable)
Write-Host "[4/4] Installing nedo package into portable runtime..."
$SitePackages = Join-Path $PyDir "Lib\site-packages"
$NedoDst = Join-Path $SitePackages "nedo"
if (Test-Path $NedoDst) { Remove-Item $NedoDst -Recurse -Force }
Copy-Item (Join-Path $ThirdPartyNedo "nedo") $NedoDst -Recurse

Write-Host "`nVerifying portable Python + CUDA + Warp..."
$env:WARP_CACHE_PATH = $WarpCacheDir
& $PyExe -c "import torch, warp as wp, nedo; print('Python:', __import__('sys').version.split()[0]); print('Torch:', torch.__version__, 'CUDA:', torch.cuda.is_available(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'none'); print('Warp:', wp.__version__)"
if ($LASTEXITCODE -ne 0) { throw "Runtime verification failed" }

Write-Host "`nPortable NeDO runtime ready at: $PyDir"
