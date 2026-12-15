@echo off
setlocal
"%~dp0python\python.exe" -B -X utf8 -m applications.end_user.book_chat.server --config "%~dp0server.toml" --tailscale %*
set "result=%errorlevel%"
if not "%result%"=="0" if "%~1"=="" pause
exit /b %result%
