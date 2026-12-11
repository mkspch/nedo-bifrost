<#
.SYNOPSIS
    Unregisters the NeDO for Maya Bifrost module (.mod) from Maya.
    Does not delete your local repository or downloaded runtime files.
#>
$ErrorActionPreference = "Stop"

$ModFile = Join-Path $env:USERPROFILE "Documents\maya\modules\nedo_bifrost.mod"
if (Test-Path $ModFile) {
    Remove-Item $ModFile -Force
    Write-Host "Removed Maya module registration: $ModFile" -ForegroundColor Green
    Write-Host "Restart Maya for the change to take effect."
} else {
    Write-Host "No Maya module file found at: $ModFile (already uninstalled)." -ForegroundColor Yellow
}
