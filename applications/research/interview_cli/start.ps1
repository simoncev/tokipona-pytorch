$ErrorActionPreference = "Stop"
Push-Location "$PSScriptRoot\..\..\.."
try {
    & ".\.venv\Scripts\python.exe" -m applications.research.interview_cli.main @args
} finally {
    Pop-Location
}
