param([ValidateSet("full", "evaluation")][string]$Scope = "full", [string]$Route = "/chat", [switch]$Build,
      [ValidateSet("legacy", "book_chat", "evidence")][string]$Application = "legacy",
      [string]$Collection, [string]$BackendConfig, [switch]$Runpod)
$ErrorActionPreference = "Stop"
if ($BackendConfig) { $BackendConfig = (Resolve-Path -LiteralPath $BackendConfig).Path }
if (!$Collection -and ($Application -eq "book_chat" -or ($Application -eq "legacy" -and $Scope -eq "full"))) {
    $Collection = Join-Path $PSScriptRoot "..\collections\books-v1"
}
if ($Collection) {
    if ($Application -eq "evidence" -or ($Application -eq "legacy" -and $Scope -ne "full")) { throw "Only Book Chat accepts a prepared collection." }
    if (!(Test-Path -LiteralPath (Join-Path $Collection "manifest.json") -PathType Leaf)) {
        throw "Missing collection at $Collection. Install it or specify -Collection DIRECTORY."
    }
    $Collection = (Resolve-Path -LiteralPath $Collection).Path
    $manifestHash = (Get-FileHash -LiteralPath (Join-Path $Collection "manifest.json") -Algorithm SHA256).Hash
}
$entry = "applications.server"
if ($Application -eq "book_chat") {
    $entry = "applications.end_user.book_chat.main"
    $Scope = "full"
    $Route = "/chat"
} elseif ($Application -eq "evidence") {
    $entry = "applications.research.evidence.main"
    $Scope = "evaluation"
    $Route = "/"
}
Push-Location (Split-Path -Parent $PSScriptRoot)
try {
    if ($Build) {
        tsc.cmd applications/end_user/book_chat/chat.ts --strict --target ES2020 --module ES2020 --moduleDetection force --noEmitOnError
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
        if ($Runpod -and $config.models -notcontains 'runpod/tokipona-mellum2-gpu-v1:latest') {
            throw "Stop the local-only server on port $port with Ctrl+C and start again with -Runpod."
        }
        if ($BackendConfig -or $config.custom_settings) {
            throw "Stop the server on port $port before changing or reloading backend settings."
        }
        if ($config.application -ne $Application) {
            throw "Another application is running on port $port. Stop it before starting $Application."
        }
        if (($Collection -and $config.collection.sha256 -ne $manifestHash) -or (!$Collection -and $config.collection)) {
            throw "A different collection is loaded on port $port. Stop that server before switching."
        }
        if ((!$Collection -and (!$config.books.'decoding-llms' -or !$config.books.'think-algorithms')) -or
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
    $options = @("--port", $port)
    if ($Runpod) { $options += "--runpod" }
    if ($BackendConfig) { $options += @("--config", $BackendConfig) }
    if ($Collection) { $options += @("--collection", $Collection) }
    if ($Application -eq "legacy") { $options += @("--scope", $Scope) }
    .\.venv\Scripts\python.exe -m $entry @options
} finally {
    Pop-Location
}
