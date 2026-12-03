@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  py -3.12 -m venv .venv
  if errorlevel 1 goto failed
)
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto failed
echo Open http://127.0.0.1:5055 in your browser when Flask is ready.
".venv\Scripts\python.exe" run.py --port 5055
if errorlevel 1 goto failed
exit /b 0
:failed
echo See the error message above. Keep this window open for troubleshooting.
pause
exit /b 1
