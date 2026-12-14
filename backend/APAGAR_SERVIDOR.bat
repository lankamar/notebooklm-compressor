@echo off
echo Apagando el servidor del compresor (puerto 8000)...
for /f "tokens=5" %%p in ('netstat -ano ^| findstr /r /c:"127.0.0.1:8000 .*LISTENING"') do taskkill /F /PID %%p
echo Listo.
pause
