param([switch]$BF16)
$ErrorActionPreference = 'Stop'
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$trainingOptions = @('--train')
if (-not $BF16) { $trainingOptions += '--four-bit' }
Push-Location $PSScriptRoot
try {
    python -m scripts.train_mellum2 @trainingOptions --steps 1 --out "runs/smoke-$stamp"
    if ($LASTEXITCODE -ne 0) { throw 'Smoke test failed. Full run was not started.' }
    python -m scripts.train_mellum2 @trainingOptions --out "runs/mellum2-30books-$stamp"
    if ($LASTEXITCODE -ne 0) { throw 'Training stopped. Inspect the run logs.' }
} finally {
    Pop-Location
}
