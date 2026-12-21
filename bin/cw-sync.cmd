@echo off
setlocal
set "PYTHONUTF8=1"
for %%I in ("%~dp0..") do set "ROOT=%%~fI"
set "PY=%ROOT%\.venv\Scripts\python.exe"
if not exist "%PY%" (
  for /f "delims=" %%P in ('where python 2^>nul') do if not defined FOUND_PY set "FOUND_PY=%%P"
  if defined FOUND_PY (
    set "PY=%FOUND_PY%"
  ) else (
    echo Python 3 is required to run cw-sync. >&2
    exit /b 1
  )
)
"%PY%" -X utf8 "%ROOT%\tools\sync.py" %*
exit /b %ERRORLEVEL%
