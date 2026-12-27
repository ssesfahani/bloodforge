param(
    [string]$Version = ""
)

$ErrorActionPreference = "Stop"

Write-Host "Checking and testing BloodForge..." -ForegroundColor Cyan
blood check --all-errors
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

blood test
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "Building bloodforge.exe..." -ForegroundColor Cyan
blood build bloodforge.main -o bloodforge.exe
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

$hash = (Get-FileHash -Path ".\bloodforge.exe" -Algorithm SHA256).Hash.ToLowerInvariant()
$line = "$hash  bloodforge.exe"
[System.IO.File]::WriteAllText((Join-Path (Get-Location) "SHA256SUMS.txt"), "$line`n", [System.Text.UTF8Encoding]::new($false))

Write-Host ""
Write-Host "Built release artifacts:" -ForegroundColor Green
Write-Host "  bloodforge.exe"
Write-Host "  SHA256SUMS.txt ($line)"

if ($Version -ne "") {
    Write-Host ""
    Write-Host "To publish on GitHub Releases:" -ForegroundColor Cyan
    Write-Host "  gh release create $Version bloodforge.exe SHA256SUMS.txt --title `"BloodForge $Version`" --generate-notes"
}
