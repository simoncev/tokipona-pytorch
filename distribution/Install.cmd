@echo off
setlocal
"%~dp0python\python.exe" -B -X utf8 "%~dp0install.py" %*
set "result=%errorlevel%"
if "%~1"=="" pause
exit /b %result%
