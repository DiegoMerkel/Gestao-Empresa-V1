@echo off
title Sistema de Gestao Integrada
cd /d "%~dp0"

set "PYTHON_EXE=C:\Users\Camila Merkel\AppData\Local\Programs\Python\Python312\python.exe"

if not exist "%PYTHON_EXE%" (
    echo [ERRO] Python nao encontrado em: "%PYTHON_EXE%"
    pause
    exit /b 1
)

if not exist "main.py" (
    echo [ERRO] Arquivo main.py nao encontrado nesta pasta.
    pause
    exit /b 1
)

"%PYTHON_EXE%" main.py

if %errorlevel% neq 0 (
    echo.
    echo [AVISO] O sistema encerrou com erro. Verifique a mensagem acima.
    pause
)
