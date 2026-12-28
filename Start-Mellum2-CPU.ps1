param([int]$Limit = 0, [int]$Threads = 4)
$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    $env:HF_HUB_OFFLINE = '1'
    $env:DO_NOT_TRACK = '1'
    & .\.venv\Scripts\python.exe -u -X utf8 -m scripts.train_mellum2_cpu --limit $Limit --threads $Threads
    if ($LASTEXITCODE -ne 0) { throw "Training stopped. Exit code $LASTEXITCODE" }
} finally {
    Pop-Location
}
