@echo off

start "PC Health Agent" cmd /k "cd /d C:\PC-health-AI && venv\Scripts\python.exe agent.py"

start "FastAPI Backend" cmd /k "cd /d C:\PC-health-AI && venv\Scripts\python.exe -m uvicorn backend.main:app --reload"

start "React Dashboard" cmd /k "cd /d C:\PC-health-AI\frontend && npm run dev"

timeout /t 5 /nobreak >nul

start http://localhost:5173

echo.
echo PC Health AI started!
pause