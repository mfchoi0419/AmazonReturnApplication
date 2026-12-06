@echo off
cd /d "%~dp0"

mongorestore --uri="mongodb://localhost:27017/" --archive=AmazonReturnService.archive.gz --gzip --stopOnError

if errorlevel 1 exit /b 1

echo MongoDB restoration completed.
pause