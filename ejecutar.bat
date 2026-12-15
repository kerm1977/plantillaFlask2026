:: ==============================================================
::   BLINDADO - NO MODIFICAR SIN PERMISO EXPLICITO DEL DUENO
::   Explicar antes de editar. Contenido sagrado protegido.
:: ==============================================================
:: ejecutar_tribu.bat
@echo off
cd /d "%~dp0"

if "%~1"=="TRIBU_WATCHER" goto tribu_watcher
if "%~1"=="CLOUD_WATCHER" goto cloud_watcher
if "%~1"=="PUENTE_WATCHER" goto puente_watcher

title Lanzador Maestro (La Tribu)
color 0B

echo =======================================================
echo     SISTEMA DE ENRUTAMIENTO: CAMINATAS LA TRIBU
echo =======================================================
echo.
echo   [1] Modo Cloudflare (Solo Dominio)
echo   [4] LIMPIEZA: Desinstalar servicio invisible
echo.
echo [!] MODO INMORTAL ACTIVO: El sistema iniciara la Opcion [1]
echo automaticamente en 10 segundos si no tocas nada...
echo.

:: Temporizador de 10 segundos que elige el 1 por defecto
choice /c 14 /t 10 /d 1 /m "Elija una opcion:"
if errorlevel 2 goto limpiar_cloudflare
if errorlevel 1 goto iniciar_cloudflare

:iniciar_cloudflare
echo [*] Liberando puertos...
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :5050 ^| findstr LISTENING') do tasklist /NH /FI "PID eq %%a" | findstr /i "python.exe" >nul && taskkill /F /PID %%a > nul 2>&1
start "TRIBU_WATCHER" cmd /c "%~f0" TRIBU_WATCHER
start "CLOUD_WATCHER" cmd /c "%~f0" CLOUD_WATCHER
start "PUENTE_WATCHER" cmd /c "%~f0" PUENTE_WATCHER
:: BLINDADO: modo servidor - ni cerrar la tapa apaga el sistema (Away Mode)
start "" /min env\Scripts\pythonw.exe mantener_despierto.py
goto fin

:limpiar_cloudflare
cloudflared.exe service uninstall
pause
exit

:fin
echo.
echo =======================================================
echo   SISTEMA BLINDADO Y CORRIENDO.
echo   Si cierras las ventanas verde o amarilla, 
echo   se volveran a abrir solas a los 3 segundos.
echo =======================================================
pause
exit

:: ===================================================
:: BUCLE INFINITO: FLASK APP
:: ===================================================
:tribu_watcher
cd /d "%~dp0"
title TRIBU_APP (Local: 5050)
color 0A
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0disable_quickedit.ps1" >nul 2>&1
set PY_CMD=python
if exist "env\Scripts\python.exe" set PY_CMD=env\Scripts\python.exe

:tribu_loop
echo [!] Corriendo La Tribu...
%PY_CMD% app.py
echo [X] SERVIDOR CAIDO O CERRADO. ¡Reviviendo en 3 segundos!
timeout /t 3 > nul
goto tribu_loop

:: ===================================================
:: BUCLE INFINITO: PUENTE CLOUDFLARE 18000 -> FLASK 5050
:: Mantiene compatibilidad si el panel remoto del túnel apunta a 18000.
:: ===================================================
:puente_watcher
cd /d "%~dp0"
title PUENTE_18000_TRIBU
color 0B
set PY_CMD=python
if exist "env\Scripts\python.exe" set PY_CMD=env\Scripts\python.exe

:puente_loop
%PY_CMD% puente_18000.py
echo [X] PUENTE 18000 CAIDO O CERRADO. ¡Reviviendo en 3 segundos!
timeout /t 3 > nul
goto puente_loop

:: ===================================================
:: BUCLE INFINITO: CLOUDFLARE TUNNEL
:: ===================================================
:cloud_watcher
cd /d "%~dp0"
title CLOUDFLARE_TUNNEL_TRIBU
color 0E
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0disable_quickedit.ps1" >nul 2>&1

:cloud_loop
set /p TOKEN=<cloudflared_token.txt
echo [!] CONECTANDO CON CLOUDFLARE...
if not exist "%~dp0logs" mkdir "%~dp0logs"
cloudflared.exe tunnel --loglevel warn --log-directory "%~dp0logs" run --protocol http2 --token %TOKEN%
echo [X] TUNEL DESCONECTADO O CERRADO. ¡Forzando reconexion en 3 segundos!
timeout /t 3 > nul
goto cloud_loop

