@echo off
echo Starting InterviewAI...

:: Start Backend
start "Backend" cmd /k "cd /d "%~dp0backend" && python -m uvicorn main:app --reload"

:: Wait 3 seconds for backend to start
timeout /t 3 /nobreak > nul

:: Start Frontend
start "Frontend" cmd /k "cd /d "%~dp0frontend" && npm run dev"

:: Wait 3 seconds for frontend to start
timeout /t 3 /nobreak > nul

:: Open browser
start "" "http://localhost:5173"

echo Both servers are starting...
echo Backend: http://localhost:8000
echo Frontend: http://localhost:5173
