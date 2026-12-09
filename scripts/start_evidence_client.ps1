$ErrorActionPreference = 'Stop'
$clientRoot = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $clientRoot
$env:VSCMD_SKIP_SENDTELEMETRY = '1'
$env:DOTNET_CLI_TELEMETRY_OPTOUT = '1'
$env:DO_NOT_TRACK = '1'
& "$clientRoot\.venv\Scripts\python.exe" -u -m tokipona_torch.evidence_web @args
