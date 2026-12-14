$ErrorActionPreference = "Stop"
Push-Location "$PSScriptRoot\..\..\.."
try {
    & ".\.venv\Scripts\python.exe" -m applications.end_user.book_cli.main @args
} finally {
    Pop-Location
}
