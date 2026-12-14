param([ValidateSet("full", "evaluation")][string]$Scope = "full")
& "$PSScriptRoot\..\start-web.ps1" -Scope $Scope -Route "/chat"
