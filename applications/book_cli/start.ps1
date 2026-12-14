$ErrorActionPreference = "Stop"
Push-Location "$PSScriptRoot\..\.."
try {
    & ".\.venv\Scripts\python.exe" -m applications.book_cli.main @args
} finally {
    Pop-Location
}
