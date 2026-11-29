
@echo off

cd /d "%~dp0"

echo Setting up Amazon Return Application...

py -3.12 --version >nul 2>&1

if errorlevel 1 (
    echo Please install Python 3.12 first.
    pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    py -3.12 -m venv .venv
    if errorlevel 1 goto error
)

.venv\Scripts\python.exe -m pip install -r requirements.txt

if errorlevel 1 goto error

echo Launching application...

.venv\Scripts\python.exe -m streamlit run app.py

pause
exit /b

:error
echo Application setup failed.
pause
exit /b 1
