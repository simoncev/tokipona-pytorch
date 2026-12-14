param([string]$Config)
& "$PSScriptRoot\..\..\start-web.ps1" -Application evidence -BackendConfig $Config
