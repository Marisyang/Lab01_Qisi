@echo off
chcp 65001 >nul
cd /d "%~dp0"
where python >nul 2>nul || (echo Python not found. & pause & exit /b 1)
where node >nul 2>nul || (echo Node.js not found. Install Node.js LTS first. & pause & exit /b 1)
where npm >nul 2>nul || (echo npm not found. Install Node.js LTS first. & pause & exit /b 1)
cd prototype\backend
if not exist .env copy .env.example .env >nul
if not exist .venv\Scripts\python.exe python -m venv .venv
if errorlevel 1 goto failed
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto failed
cd ..\frontend-react
call npm install --no-audit --no-fund
if errorlevel 1 goto failed
call npm run build
if errorlevel 1 goto failed
cd ..\backend
echo Open http://127.0.0.1:8000/app/ in your browser.
.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000
pause
exit /b
:failed
echo Setup failed. Capture the error and send it for troubleshooting.
pause
exit /b 1
