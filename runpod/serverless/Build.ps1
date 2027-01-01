[CmdletBinding()]
param([switch]$TestOnly)
$ErrorActionPreference = 'Stop'
$root = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$docker = (Get-Command docker.exe -ErrorAction SilentlyContinue).Source
if (-not $docker) { $docker = "$HOME\AppData\Local\Programs\DockerDesktop\resources\bin\docker.exe" }
if (-not (Test-Path -LiteralPath $docker)) { throw "Docker CLI missing. Open a new PowerShell after installing Docker Desktop." }
# Docker invokes its credential helper by name, even when docker.exe was
# launched by absolute path. Keep both available for this PowerShell session.
$dockerBin = Split-Path -Parent $docker
if (($env:Path -split ';') -notcontains $dockerBin) {
    $env:Path = "$dockerBin;$env:Path"
}
$os = & $docker info --format '{{.OSType}}'
if ($LASTEXITCODE -ne 0) { throw 'Cannot access Docker Desktop. Check engine status and run from your own PowerShell.' }
if ($os -ne 'linux') { throw 'Start Docker Desktop in Linux container mode.' }
$image = 'tokipona-mellum2:gpu-dda12688-v1'
if (-not $TestOnly) {
    & "$root\.venv\Scripts\python.exe" "$PSScriptRoot\stage.py"
    if ($LASTEXITCODE -ne 0) { throw 'Model verification failed' }
    & $docker build --platform linux/amd64 --tag $image "$root\runs\mellum-worker"
    if ($LASTEXITCODE -ne 0) { throw 'Build failed' }
}
$memory = & $docker info --format '{{.MemTotal}}'
if ($LASTEXITCODE -ne 0 -or [long]$memory -le 0) { throw 'Cannot read Docker memory.' }
if ([long]$memory -lt 14GB) {
    Write-Host 'Docker has less than 14 GiB. Checking packaged files and SDK without loading model weights.'
    Get-Content -Raw "$PSScriptRoot\check_image.py" | & $docker run --pull never --rm -i --network none --workdir /opt --entrypoint /opt/worker/bin/python $image -
    if ($LASTEXITCODE -ne 0) { throw 'Container package check failed' }
    Write-Host 'Package verified. CPU inference skipped. Test inference on Runpod before enabling traffic.'
} else {
    & $docker run --pull never --rm --network none $image --smoke
    if ($LASTEXITCODE -ne 0) { throw 'Container smoke test failed' }
}
Write-Host "Local image: $image. Nothing was pushed."
