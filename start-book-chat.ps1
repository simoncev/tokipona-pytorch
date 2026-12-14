param([ValidateSet("full", "evaluation")][string]$Scope = "full")
& "$PSScriptRoot\applications\start-web.ps1" -Scope $Scope -Build
