param([ValidateSet("full", "evaluation")][string]$Scope = "evaluation")
& "$PSScriptRoot\..\start-web.ps1" -Scope $Scope -Route "/"
