@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  echo Python 3 est requis. Installe-le depuis https://www.python.org/
  pause
  exit /b 1
)
if not exist ".venv\Scripts\python.exe" (
  py -3 -m venv .venv
  if errorlevel 1 goto error
)
call ".venv\Scripts\activate.bat"
python -m pip install --upgrade pip
pip install -r requirements.txt
if errorlevel 1 goto error
python -m app.main
pause
exit /b 0
:error
echo Une erreur est survenue pendant l'installation ou le lancement.
pause
exit /b 1
