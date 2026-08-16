@echo off
cd /d "%~dp0"
title AeroTrace A(Q)I System Setup
cls

echo =====================================================================
echo    AEROTRACE A(Q)I - URBAN POLLUTION INTERVENTION INTELLIGENCE
echo =====================================================================
echo.

echo [1/5] Starting PostGIS Database Container (aerotrace-db)...
docker compose up -d db
if %ERRORLEVEL% neq 0 (
    echo.
    echo ❌ ERROR: Failed to start database container. Make sure Docker Desktop is running!
    pause
    exit /b %ERRORLEVEL%
)
echo DB container started successfully!
echo.

echo Waiting for database to initialize...
timeout /t 4 /nobreak > nul
echo.

echo [2/5] Installing Python Dependencies and Seeding Initial Pune Data...
python -m pip install -r requirements.txt
python db/seed_data.py
if %ERRORLEVEL% neq 0 (
    echo.
    echo ⚠️ WARNING: Database seeding failed.
    echo Make sure Docker DB container is active and .env contains valid credentials.
    echo.
) else (
    echo DB seeding completed successfully!
)
echo.

echo [3/5] Starting FastAPI Backend Server on port 8000...
start "AeroTrace Backend Server" cmd /k "title AeroTrace FastAPI Backend && python -m uvicorn api.main:app --reload --port 8000"

timeout /t 2 /nobreak > nul
echo Backend server spawned at http://localhost:8000!
echo.

echo [4/5] Starting Background Scheduler (CPCB / OWM / Overpass)...
start "AeroTrace Background Scheduler" cmd /k "title AeroTrace Background Scheduler && python scheduler/scheduler.py"
echo Scheduler spawned in a new window!
echo.

echo [5/5] Launching Frontend Development Server...
cd frontend
if not exist node_modules (
    echo Node modules not found. Installing dependencies...
    call npm install
)
start "AeroTrace Vite Frontend" cmd /k "title AeroTrace React Frontend (Vite) && npm run dev"
echo Frontend spawned in a new window!
echo.

echo =====================================================================
echo 🎉 SUCCESS! AeroTrace A(Q)I is running.
echo.
echo - Keep terminal windows open.
echo - Frontend: http://localhost:5173
echo - Backend API: http://localhost:8000
echo - API docs: http://localhost:8000/docs
echo =====================================================================
echo.
pause
