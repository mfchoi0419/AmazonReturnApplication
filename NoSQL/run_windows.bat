@echo off

cd /d "%~dp0"

if not exist ".venv" (
    py -3.12 -m venv .venv
    if errorlevel 1 exit /b 1
)

call .venv\Scripts\activate.bat

python -m pip install -r requirements.txt
if errorlevel 1 exit /b 1

if not exist ".env" (
    copy .env.example .env
    echo Configure your database credentials in .env
    exit /b 1
)

echo === DATABASE CONNECTION TEST ===
python database.py
if errorlevel 1 exit /b 1

echo === DATA MIGRATION ===
python migrate.py
if errorlevel 1 exit /b 1

echo === DATA VALIDATION ===
python validate.py
if errorlevel 1 exit /b 1

echo === QUERY VERIFICATION ===
python verify_queries.py
if errorlevel 1 exit /b 1

echo === ALL OPERATIONS COMPLETED ===

pause