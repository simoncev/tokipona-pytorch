# Windows PowerShell 5.1 and PowerShell 7
param(
    [Parameter(Position=0)]
    [ValidateSet('Prepare','Configure','Check','Upload','Sync','Setup','Smoke','Start','Status','Pause','Resume','Download','Code')]
    [string]$Action='Prepare',
    [string]$Address,
    [ValidateRange(1,65535)][int]$Port,
    [switch]$Preview
)
$ErrorActionPreference='Stop'
$target='tokipona-runpod'
$base='/workspace/tokipona'
$remoteRun="$base/runs/mellum2-gpu-v1"
$sshDir=Join-Path $HOME '.ssh'
$profilePath=Join-Path $sshDir 'tokipona-runpod.conf'
$mainConfig=Join-Path $sshDir 'config'
$utf8=New-Object System.Text.UTF8Encoding($false)

function Invoke-CheckedProgram {
    param([string]$Program,[string[]]$Arguments)
    & $Program @Arguments
    if ($LASTEXITCODE -ne 0) { throw "$Program failed ($LASTEXITCODE)" }
}
function Invoke-PodCommand([string]$Command) {
    Invoke-CheckedProgram 'ssh.exe' @('-F',$profilePath,$target,$Command)
}
function New-TrainingArchive {
    Invoke-CheckedProgram '.\.venv\Scripts\python.exe' @('-S','-m','scripts.package_runpod')
}

Push-Location $PSScriptRoot
try {
    if ($Preview -and $Action -ne 'Configure') { throw 'Preview applies only to Configure' }
    if ($Action -eq 'Prepare') { New-TrainingArchive; return }
    if ($Action -eq 'Configure') {
        if (!$Port -or $Address -notmatch '^([0-9]{1,3}\.){3}[0-9]{1,3}$' -or
            ![System.Net.IPAddress]::TryParse($Address,[ref]([System.Net.IPAddress]$null))) {
            throw 'Use -Address and -Port from the current SSH over exposed TCP command.'
        }
        if (!(Test-Path (Join-Path $sshDir 'id_ed25519'))) { throw 'Missing laptop SSH key' }
        $marker='# Managed by Tokipona Runpod.ps1'
        if ((Test-Path $profilePath) -and (Get-Content $profilePath -First 1) -ne $marker) {
            throw 'Existing unmanaged profile. No changes made.'
        }
        $profileText=@"
$marker
Host $target
    HostName $Address
    User root
    Port $Port
    IdentityFile ~/.ssh/id_ed25519
    IdentitiesOnly yes
    PasswordAuthentication no
    ServerAliveInterval 30
    ServerAliveCountMax 4
"@
        if ($Preview) {
            $previewFile=Join-Path $PSScriptRoot 'runs/runpod-ssh.preview'
            [IO.File]::WriteAllText($previewFile,$profileText + "`n",$utf8)
            Invoke-CheckedProgram 'ssh.exe' @('-G','-F',$previewFile,$target) | Select-String '^(hostname|user |port |identityfile)'
            return
        }
        $include='Include ~/.ssh/tokipona-runpod.conf'
        $original=if (Test-Path $mainConfig) { [IO.File]::ReadAllText($mainConfig) } else { '' }
        if (!$original.StartsWith($include) -and $original -match '(?im)^\s*Host\s+.*tokipona-runpod') {
            throw 'SSH alias already exists. No changes made.'
        }
        [IO.File]::WriteAllText($profilePath,$profileText + "`n",$utf8)
        if (!$original.StartsWith($include)) {
            if (Test-Path $mainConfig) {
                Copy-Item -LiteralPath $mainConfig -Destination "$mainConfig.backup-$([DateTime]::UtcNow.Ticks)"
            }
            [IO.File]::WriteAllText($mainConfig,"$include`nHost *`n" + $original,$utf8)
        }
        Invoke-CheckedProgram 'ssh.exe' @('-G',$target) | Select-String '^(hostname|user |port |identityfile)'
        return
    }
    if (!(Test-Path $profilePath)) { throw 'Run Configure first.' }
    $storage="mountpoint -q /workspace && test `"`$(findmnt -n -o FSTYPE -T /workspace)`" != overlay || { echo 'Persistent /workspace mount required'; exit 1; }"
    switch ($Action) {
        'Check' {
            Invoke-PodCommand "set -e; hostname; nvidia-smi --query-gpu=name,memory.total --format=csv; df -h /workspace; findmnt -T /workspace; $storage"
        }
        'Upload' {
            New-TrainingArchive
            $zip='runs/tokipona-runpod.zip'
            $digest=(Get-FileHash $zip -Algorithm SHA256).Hash.ToLowerInvariant()
            Invoke-PodCommand "$storage; umask 077; mkdir -p $base && test ! -e $base/scripts/train_mellum2.py"
            Invoke-CheckedProgram 'scp.exe' @('-F',$profilePath,$zip,"${target}:$base/package.zip")
            Invoke-PodCommand "umask 077; cd $base && echo '$digest  package.zip' | sha256sum -c - && python -m zipfile -e package.zip . && python runpod/pod.py check"
        }
        'Sync' {
            $stamp=[guid]::NewGuid().ToString('N')
            $stage="$base/runs/update-$stamp"
            $runner=(Get-FileHash runpod/pod.py -Algorithm SHA256).Hash
            $trainer=(Get-FileHash scripts/train_mellum2.py -Algorithm SHA256).Hash
            Invoke-PodCommand "$storage; umask 077; cd $base && test -f scripts/train_mellum2.py && test -f runpod/pod.py && mkdir $stage"
            Invoke-CheckedProgram 'scp.exe' @('-F',$profilePath,'runpod/pod.py','scripts/train_mellum2.py',"${target}:$stage/")
            Invoke-PodCommand "set -e; cd $base; exec 9>/tmp/tokipona-gpu.lock; flock -n 9; test ! -d runs/mellum2-gpu-v1; echo '$runner  $stage/pod.py' | sha256sum -c -; echo '$trainer  $stage/train_mellum2.py' | sha256sum -c -; cp runpod/pod.py $stage/previous-pod.py; cp scripts/train_mellum2.py $stage/previous-trainer.py; cp $stage/pod.py runpod/pod.py; cp $stage/train_mellum2.py scripts/train_mellum2.py; python runpod/pod.py check"
        }
        'Download' {
            Invoke-PodCommand "cd $remoteRun && test -f complete && test -s adapter/adapter_model.safetensors"
            $dest="runs/gpu-export-$(Get-Date -Format yyyyMMdd-HHmmss)"
            New-Item -ItemType Directory -Path $dest | Out-Null
            Invoke-CheckedProgram 'scp.exe' @('-F',$profilePath,'-r',"${target}:$remoteRun",$dest)
            $result=Join-Path $dest 'mellum2-gpu-v1'
            if (!(Test-Path "$result/complete") -or !(Test-Path "$result/adapter/adapter_model.safetensors")) {
                throw 'Export incomplete'
            }
            Write-Output "Saved $result"
        }
        'Code' { Invoke-CheckedProgram 'code' @('--new-window','--remote',"ssh-remote+$target",$base) }
        default { Invoke-PodCommand "cd $base && python runpod/pod.py $($Action.ToLowerInvariant())" }
    }
} finally { Pop-Location }
