param([ValidateSet("full", "evaluation")][string]$Scope = "full")
$ErrorActionPreference = "Stop"
Push-Location $PSScriptRoot
try {
    tsc.cmd tokipona_torch/web/chat.ts --strict --target ES2020 --module ES2020 --moduleDetection force --noEmitOnError
    if ($LASTEXITCODE -ne 0) { throw "TypeScript compilation failed" }
    $port = if ($Scope -eq "full") { 8767 } else { 8766 }
    $base = "http://127.0.0.1:$port"
    $config = $null
    try {
        $config = Invoke-RestMethod "$base/api/config" -TimeoutSec 5
    } catch {
        if ($_.Exception.Response) { throw }
    }
    if ($config) {
        if ($config.scope -ne $Scope -and -not ($Scope -eq "evaluation" -and $config.index_scope -like "Training-referenced*")) { throw "Different service on port $port" }
        Write-Host "Book Chat is running at $base/chat"
        return
    }
    Write-Host "Book Chat will be available at $base/chat"
    .\.venv\Scripts\python.exe -m tokipona_torch.evidence_web --port $port --scope $Scope
} finally {
    Pop-Location
}

