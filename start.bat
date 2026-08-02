@echo off
REM SecuLearn launcher. Double-click to start backend + frontend and open the browser.
REM Kept ASCII-only on purpose: batch files with non-ASCII text are fragile across
REM Windows codepage/locale settings and can break command parsing unpredictably.

cd /d "%~dp0"
title SecuLearn Launcher

echo ============================================
echo  Starting SecuLearn
echo ============================================

REM --- Docker check (optional; falls back to local runner if missing) ---
docker info >nul 2>&1
if errorlevel 1 (
    echo [WARN] Docker is not reachable. Start Docker Desktop for isolated exercises.
    echo        Without Docker, exercises fall back to an unisolated local runner.
    echo.
)

REM --- Backend: create venv + install deps on first run ---
if not exist ".venv\Scripts\python.exe" (
    echo [setup] Creating Python virtual environment...
    python -m venv .venv
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt --quiet
)

REM --- Frontend: npm install on first run ---
if not exist "frontend\node_modules" (
    echo [setup] Installing frontend dependencies...
    pushd frontend
    call npm install
    popd
)

REM --- Skip if already running (avoid duplicate windows) ---
set BACKEND_UP=0
set FRONTEND_UP=0
for /f %%A in ('powershell -NoProfile -Command "if (Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue) {1} else {0}"') do set BACKEND_UP=%%A
for /f %%A in ('powershell -NoProfile -Command "if (Get-NetTCPConnection -LocalPort 5173 -State Listen -ErrorAction SilentlyContinue) {1} else {0}"') do set FRONTEND_UP=%%A

if "%BACKEND_UP%"=="1" (
    echo [skip] Backend already running on :8000
) else (
    echo Starting backend on :8000 ...
    start "SecuLearn Backend" cmd /k "cd /d "%~dp0" && .venv\Scripts\python.exe -m uvicorn seculearn.api:app --port 8000"
)

if "%FRONTEND_UP%"=="1" (
    echo [skip] Frontend already running on :5173
) else (
    echo Starting frontend on :5173 ...
    start "SecuLearn Frontend" cmd /k "cd /d "%~dp0frontend" && npm run dev"
)

echo.
echo Waiting for servers to come up...
timeout /t 5 /nobreak >nul

start "" http://localhost:5173

echo.
echo ============================================
echo  Done. Your browser should open shortly.
echo  To stop: run stop.bat, or close the two
echo  console windows that were opened.
echo ============================================
pause
