@echo off
echo ========================================
echo gRPC Demo - Quick Start Script
echo ========================================
echo.

echo [1/4] Generating gRPC code from proto files...
cd grpc-proto
python generate.py
if %errorlevel% neq 0 (
    echo Error: Failed to generate gRPC code
    echo Please make sure grpcio-tools is installed: pip install grpcio-tools
    pause
    exit /b 1
)
cd ..
echo.

echo [2/4] Starting RabbitMQ with Docker...
docker run -d --name rabbitmq -p 5672:5672 -p 15672:15672 rabbitmq:3-management
if %errorlevel% neq 0 (
    echo Warning: Failed to start RabbitMQ. It might already be running.
    echo Continuing anyway...
)
echo Waiting for RabbitMQ to be ready...
timeout /t 10 /nobreak
echo.

echo [3/4] Starting services...
echo.
echo Opening 3 terminal windows for services...
echo.

start "API 2 - gRPC Server" cmd /k "cd api2 && pip install -q -r requirements.txt && python main.py"
timeout /t 3 /nobreak

start "API 1 - FastAPI" cmd /k "cd api1 && pip install -q -r requirements.txt && python main.py"
timeout /t 3 /nobreak

start "Logger Service" cmd /k "cd logger-service && pip install -q -r requirements.txt && python main.py"
timeout /t 3 /nobreak

echo.
echo [4/4] Opening frontend in browser...
start frontend\index.html

echo.
echo ========================================
echo All services started!
echo ========================================
echo.
echo Services:
echo   - API 1 (FastAPI):    http://localhost:8001
echo   - API 2 (gRPC):       localhost:50051
echo   - RabbitMQ UI:        http://localhost:15672 (guest/guest)
echo   - Frontend:           Opened in browser
echo.
echo To stop all services:
echo   1. Close the 3 terminal windows
echo   2. Run: docker stop rabbitmq
echo   3. Run: docker rm rabbitmq
echo.
echo Press any key to exit this window...
pause > nul
