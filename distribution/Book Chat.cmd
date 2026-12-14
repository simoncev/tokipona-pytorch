@echo off
setlocal
set "HF_HUB_OFFLINE=1"
set "HF_HUB_DISABLE_TELEMETRY=1"
set "DO_NOT_TRACK=1"
"%~dp0python\python.exe" -B -X utf8 -m applications.end_user.book_chat.main --config "%~dp0app\config\torch-bm25.toml" --open-browser %*
set "result=%errorlevel%"
if not "%result%"=="0" if "%~1"=="" pause
exit /b %result%
