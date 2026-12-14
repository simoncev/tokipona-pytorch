param([ValidateSet("full", "evaluation")][string]$Scope = "full", [string]$Route = "/chat", [switch]$Build)
$ErrorActionPreference = "Stop"
Push-Location (Split-Path -Parent $PSScriptRoot)
try {
    if ($Build) {
        tsc.cmd applications/book_chat/chat.ts --strict --target ES2020 --module ES2020 --moduleDetection force --noEmitOnError
        if ($LASTEXITCODE -ne 0) { throw "TypeScript compilation failed" }
    }
    $port = if ($Scope -eq "full") { 3000 } else { 8766 }
    $base = "http://127.0.0.1:$port"
    $config = $null
    try {
        $config = Invoke-RestMethod "$base/api/config" -TimeoutSec 5
    } catch {
        if ($_.Exception.Response) { throw }
    }
    if ($config) {
        if (!$config.books.'decoding-llms' -or !$config.books.'think-algorithms' -or
            ($config.models -contains 'tokipona-decoding-llms-v1:latest' -and $config.default_model -ne 'tokipona-decoding-llms-v1:latest')) {
            throw "The server on port $port has an older catalog or model setting. Stop it with Ctrl+C in its terminal and run this launcher again."
        }
        if ($config.answer_modes -notcontains "contextual") {
            throw "The server on port $port predates Contextual mode. Stop it with Ctrl+C in its terminal, then rerun this launcher."
        }
        if ($config.scope -ne $Scope -and -not ($Scope -eq "evaluation" -and $config.index_scope -like "Training-referenced*")) { throw "Different service on port $port" }
        Write-Host "The application is running at $base$Route"
        return
    }
    Write-Host "The application will be available at $base$Route"
    .\.venv\Scripts\python.exe -m applications.server --port $port --scope $Scope
} finally {
    Pop-Location
}

