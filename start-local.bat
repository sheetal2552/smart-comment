@echo off
REM Smart Comments App - Local Development Server Script for Windows
REM This script will start the backend and frontend development servers locally (without Docker)

echo ========================================================
echo Smart Comments App - Local Development Server (Windows)
echo ========================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed. Please install Python 3.11+
    exit /b 1
)

REM Check if Node.js is installed
node --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js is not installed. Please install Node.js 20+
    exit /b 1
)

echo [OK] Python installed
echo [OK] Node.js installed
echo.

REM Backend Setup
echo Setting up Backend...
cd backend

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing Python dependencies...
python -m pip install --quiet --upgrade pip
python -m pip install --quiet -r requirements\base.txt

REM Create .env if it doesn't exist
if not exist ".env" (
    echo Creating .env file...
    copy .env.example .env
    echo [WARNING] Please edit backend\.env with your database credentials
)

REM Create migrations if needed
echo Creating migrations...
python manage.py makemigrations

REM Run migrations
echo Running database migrations...
python manage.py migrate

REM Create cache table for Django REST Framework throttling
echo Creating cache table...
python manage.py createcachetable

echo [OK] Backend setup complete
cd ..
echo.

REM Frontend Setup
echo Setting up Frontend...
cd frontend

REM Install dependencies
if not exist "node_modules" (
    echo Installing npm dependencies...
    call npm install
) else (
    echo Dependencies already installed
)

REM Create .env if it doesn't exist
if not exist ".env" (
    echo Creating .env file...
    copy .env.example .env
)

echo [OK] Frontend setup complete
cd ..
echo.

REM Create sample data (optional)
set /p CREATE_DATA="Do you want to create sample data? (y/n): "
if /i "%CREATE_DATA%"=="y" (
    cd backend
    call venv\Scripts\activate.bat
    python init_sample_data.py
    cd ..
)

echo.
echo Starting servers...
echo.

REM Start backend server in new window
echo Starting Django backend server on http://localhost:8000
start "Django Backend" /min cmd /c "cd backend && venv\Scripts\activate.bat && python manage.py runserver"

REM Wait a bit for backend to start
timeout /t 5 /nobreak >nul

REM Start frontend server in new window
echo Starting React frontend server on http://localhost:5173
start "React Frontend" /min cmd /c "cd frontend && npm run dev"

echo.
echo ========================================================
echo Servers are running!
echo ========================================================
echo.
echo Access your application:
echo   - Frontend:       http://localhost:5173
echo   - Backend API:    http://localhost:8000
echo   - API Docs:       http://localhost:8000/api/docs/
echo   - Django Admin:   http://localhost:8000/admin/
echo   - Moderator View: http://localhost:5173/moderator
echo.
echo Servers are running in separate windows (minimized)
echo Close the terminal windows to stop the servers
echo.
pause
