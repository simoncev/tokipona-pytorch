@echo off
setlocal
pushd "%~dp0.." || exit /b 1
".venv\Scripts\python.exe" -B -X utf8 -m scripts.local_smtp
set "result=%errorlevel%"
popd
if not "%result%"=="0" pause
exit /b %result%
