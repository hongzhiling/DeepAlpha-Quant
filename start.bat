@echo off
title DeepAlpha-Quant Launcher
echo ===================================================
echo      DeepAlpha-Quant Intelligent Trading System
echo ===================================================
echo.
echo [1] Start Trading (Paper Mode)
echo [2] Start Dashboard
echo [3] System Diagnosis
echo [4] Generate Demo Data
echo.
set /p choice=Please select (1-4): 

if "%choice%"=="1" python manage.py run --mode PAPER
if "%choice%"=="2" python manage.py dashboard
if "%choice%"=="3" python manage.py doctor
if "%choice%"=="4" python manage.py gen-data

pause