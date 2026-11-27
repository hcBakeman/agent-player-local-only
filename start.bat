@echo off
title Agent Player
echo ========================================================
echo   Agent Player - Automaattinen Video Player
echo ========================================================
echo.
echo Kaynnistetaan palvelin ja avataan selain...
echo Osoite: http://localhost:8080
echo.

start http://localhost:8080
python server.py

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [VIRHE] Palvelimen kaynnistys epaonnistui.
    echo Varmista etta Python on asennettu ja loytyy PATH-ymparistomuuttujasta.
    pause
)
