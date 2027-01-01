param([ValidateSet("full", "evaluation")][string]$Scope = "full", [switch]$Runpod)
if ($Runpod) {
    if ($Scope -ne "full") { throw "Runpod is available only for Book Chat." }
    & "$PSScriptRoot\applications\start-web.ps1" -Application book_chat -Build -Runpod
    return
}
& "$PSScriptRoot\applications\start-web.ps1" -Scope $Scope -Build
