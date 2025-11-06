@echo off
REM Unified Agent Platform - Quick Start Script (Windows)
REM This script helps you get the UAP running quickly on Windows

echo ==========================================
echo Unified Agent Platform - Quick Start
echo ==========================================
echo.

REM Check if running in correct directory
if not exist "docker-compose.yml" (
    echo [ERROR] Please run this script from the unified-agent-platform directory
    exit /b 1
)

echo What would you like to do?
echo.
echo 1) Setup development environment (first time setup)
echo 2) Start the platform (infrastructure + services)
echo 3) Stop the platform
echo 4) View logs
echo 5) Run tests
echo 6) Clean everything (WARNING: removes all data)
echo.

set /p choice="Enter your choice (1-6): "

if "%choice%"=="1" goto setup
if "%choice%"=="2" goto start
if "%choice%"=="3" goto stop
if "%choice%"=="4" goto logs
if "%choice%"=="5" goto test
if "%choice%"=="6" goto clean
echo Invalid choice
exit /b 1

:setup
echo.
echo [SETUP] Setting up development environment...
echo.

REM Create virtual environment
if not exist "venv" (
    echo [SETUP] Creating Python virtual environment...
    python -m venv venv
    echo [OK] Virtual environment created
) else (
    echo [OK] Virtual environment already exists
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install Python dependencies
echo.
echo [SETUP] Installing Python dependencies...
python -m pip install --upgrade pip
pip install -r requirements.txt
echo [OK] Python dependencies installed

REM Create .env file
if not exist ".env" (
    echo.
    echo [SETUP] Creating .env file...
    (
        echo # Unified Agent Platform - Environment Variables
        echo.
        echo # Database
        echo DATABASE_URL=postgresql+asyncpg://uap:changeme_in_production@localhost:5432/uap
        echo.
        echo # Redis
        echo REDIS_URL=redis://localhost:6379
        echo.
        echo # Kafka
        echo KAFKA_BOOTSTRAP_SERVERS=localhost:9093
        echo.
        echo # Security
        echo SECRET_KEY=CHANGE_ME_TO_RANDOM_SECRET
        echo ENVIRONMENT=development
        echo.
        echo # API
        echo API_HOST=0.0.0.0
        echo API_PORT=8000
        echo.
        echo # Dashboard
        echo NEXT_PUBLIC_API_URL=http://localhost:8000
        echo NEXT_PUBLIC_WS_URL=ws://localhost:8000/ws
    ) > .env
    echo [OK] .env file created
) else (
    echo [OK] .env file already exists
)

REM Pull Docker images
echo.
echo [SETUP] Pulling Docker images...
docker-compose pull
echo [OK] Docker images pulled

echo.
echo [SUCCESS] Development environment setup complete!
echo.
echo Next steps:
echo   1. Run 'quickstart.bat' again and choose option 2 to start the platform
echo   2. Or manually: docker-compose up -d
echo.
goto end

:start
echo.
echo [START] Starting Unified Agent Platform...
echo.

echo [START] Starting infrastructure (PostgreSQL, Redis, Kafka)...
docker-compose up -d postgres redis zookeeper kafka
echo [OK] Infrastructure started

echo.
echo [WAIT] Waiting for services to be healthy (30 seconds)...
timeout /t 30 /nobreak > nul

echo.
echo [START] Starting application services...
docker-compose up -d api agents prometheus grafana loki

echo.
echo [SUCCESS] Platform started successfully!
echo.
echo Access points:
echo   - API:        http://localhost:8000
echo   - API Docs:   http://localhost:8000/docs
echo   - Dashboard:  http://localhost:3000 (run 'cd web\dashboard ^&^& npm run dev')
echo   - Grafana:    http://localhost:3001 (admin/changeme_in_production)
echo   - Prometheus: http://localhost:9090
echo.
echo View logs: docker-compose logs -f
echo Stop platform: docker-compose down
echo.
goto end

:stop
echo.
echo [STOP] Stopping Unified Agent Platform...
docker-compose down
echo [OK] Platform stopped
goto end

:logs
echo.
echo [LOGS] Viewing logs (Ctrl+C to exit)...
echo.
docker-compose logs -f
goto end

:test
echo.
echo [TEST] Running tests...
echo.

call venv\Scripts\activate.bat

if exist "tests" (
    pytest tests\ -v --cov=core --cov=agents --cov=api
) else (
    echo [WARNING] No tests directory found. Create tests\ directory and add tests.
)
goto end

:clean
echo.
echo [WARNING] This will remove all containers, volumes, and data!
set /p confirm="Are you sure? (yes/no): "

if "%confirm%"=="yes" (
    echo.
    echo [CLEAN] Cleaning everything...
    docker-compose down -v
    rmdir /s /q venv 2>nul
    del .env 2>nul
    echo [OK] Cleanup complete
) else (
    echo [CANCELLED] Cleanup cancelled
)
goto end

:end
echo.
echo Done!
