# Build the HTTPS edition using the versions pinned in distribution/build.py.
[CmdletBinding()]
param([string]$OutputPath)

$ErrorActionPreference = 'Stop'
$python = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $python -PathType Leaf)) {
    throw "Missing project interpreter: $python"
}
if ($OutputPath) {
    $OutputPath = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutputPath)
}

Push-Location -LiteralPath $PSScriptRoot
try {
    $release = & $python -c 'from distribution.build import NAME, LLAMA_RELEASE, CADDY_RELEASE, LLAMA_SHA256, CADDY_SHA256; print(NAME); print(LLAMA_RELEASE); print(CADDY_RELEASE); print(LLAMA_SHA256); print(CADDY_SHA256)'
    if ($LASTEXITCODE -ne 0) { throw 'Could not read the distribution versions.' }
    $name, $llama, $caddy, $llamaHash, $caddyHash = $release
    $llamaZip = "dist\llama-$llama-bin-win-cpu-x64.zip"
    $caddyZip = "dist\caddy_$($caddy)_windows_amd64.zip"
    if (-not $OutputPath) {
        $stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
        $OutputPath = Join-Path $PSScriptRoot "dist\$name-https-$stamp.zip"
    }
    if (Test-Path -LiteralPath $OutputPath) {
        throw "Output already exists: $OutputPath"
    }

    New-Item -ItemType Directory -Path 'dist' -Force | Out-Null
    $archives = @(
        @{ Path = $llamaZip; Hash = $llamaHash; Url = "https://github.com/ggml-org/llama.cpp/releases/download/$llama" }
        @{ Path = $caddyZip; Hash = $caddyHash; Url = "https://github.com/caddyserver/caddy/releases/download/v$caddy" }
    )
    foreach ($archive in $archives) {
        if (Test-Path -LiteralPath $archive.Path -PathType Leaf) { continue }
        $filename = Split-Path -Leaf $archive.Path
        $tmp = Join-Path $PSScriptRoot "dist\$filename.$([guid]::NewGuid()).part"
        try {
            Write-Host "Downloading $filename"
            Invoke-WebRequest -UseBasicParsing -Uri "$($archive.Url)/$filename" -OutFile $tmp -TimeoutSec 180
            if ((Get-FileHash -LiteralPath $tmp -Algorithm SHA256).Hash -ne $archive.Hash) {
                throw "Checksum mismatch: $filename"
            }
            Move-Item -LiteralPath $tmp -Destination $archive.Path
        } finally {
            if (Test-Path -LiteralPath $tmp) { Remove-Item -LiteralPath $tmp }
        }
    }

    Write-Host "Building $OutputPath"
    & $python -m distribution.build --llama-zip $llamaZip --caddy-zip $caddyZip --output $OutputPath
    if ($LASTEXITCODE -ne 0) { throw "Server build failed with exit code $LASTEXITCODE." }
} finally {
    Pop-Location
}
