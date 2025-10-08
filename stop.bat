@echo off
echo Stopping all gRPC Demo services...
echo.

echo [1/3] Stopping Docker containers...
docker stop rabbitmq 2>nul
docker rm rabbitmq 2>nul
echo.

echo [2/3] Killing Python processes...
taskkill /F /IM python.exe /FI "WINDOWTITLE eq API*" 2>nul
taskkill /F /IM python.exe /FI "WINDOWTITLE eq Logger*" 2>nul
echo.

echo [3/3] Cleanup complete!
echo.
echo All services stopped.
pause
