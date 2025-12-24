@echo off
echo Starting Smart Threat Detection Frontend...
echo.

echo Checking Node.js installation...
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Node.js is not installed!
    echo Please install Node.js from: https://nodejs.org/
    echo Then run this script again.
    pause
    exit /b 1
)

echo Node.js found!
echo.

cd frontend

echo Installing dependencies...
npm install

echo.
echo Starting React development server...
echo The frontend will be available at: http://localhost:3000
echo.

npm start

pause