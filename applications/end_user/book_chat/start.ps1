param([string]$Collection, [string]$Config)
& "$PSScriptRoot\..\..\start-web.ps1" -Application book_chat -Collection $Collection -BackendConfig $Config
