$ErrorActionPreference = "Stop"
Push-Location "$PSScriptRoot\..\.."
try {
    & ".\.venv\Scripts\python.exe" -m applications.ollama_console.main @args
} finally {
    Pop-Location
}
