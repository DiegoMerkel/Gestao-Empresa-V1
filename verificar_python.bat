@echo off
chcp 65001 >nul
title Diagnostico de Python - Sistema de Gestao Integrada
color 0F

echo ========================================================
echo   DIAGNOSTICO E LOCALIZACAO DO PYTHON NO WINDOWS
echo ========================================================
echo.

echo [1/4] Verificando comando 'py' no sistema...
where py >nul 2>&1
if %errorlevel%==0 (
    echo   [OK] Comando 'py' encontrado em:
    where py
) else (
    echo   [X] Comando 'py' NAO encontrado.
)
echo.

echo [2/4] Verificando comando 'python' no PATH...
where python 2>nul | findstr /i /v "WindowsApps" >nul
if %errorlevel%==0 (
    echo   [OK] Python real encontrado no PATH:
    where python | findstr /i /v "WindowsApps"
) else (
    echo   [X] Python real NAO esta no PATH ou esta bloqueado pelo alias da Microsoft Store.
)
echo.

echo [3/4] Buscando ambiente virtual (.venv / venv) na pasta do projeto...
set "VENV_PY="
if exist ".venv\Scripts\python.exe" set "VENV_PY=.venv\Scripts\python.exe"
if exist "venv\Scripts\python.exe" set "VENV_PY=venv\Scripts\python.exe"

if defined VENV_PY (
    echo   [OK] Ambiente virtual encontrado: %VENV_PY%
) else (
    echo   [X] Nenhum ambiente virtual encontrado nesta pasta.
)
echo.

echo [4/4] Vasculhando pastas padrao de instalacao no disco C:...
set "PYTHON_ENCONTRADO="

if defined VENV_PY (
    set "PYTHON_ENCONTRADO=%VENV_PY%"
)

if not defined PYTHON_ENCONTRADO (
    for /f "delims=" %%i in ('dir /s /b "%LocalAppData%\Programs\Python\python.exe" 2^>nul') do (
        echo   [OK] Encontrado em LocalAppData: %%i
        if not defined PYTHON_ENCONTRADO set "PYTHON_ENCONTRADO=%%i"
    )
)

if not defined PYTHON_ENCONTRADO (
    for /f "delims=" %%i in ('dir /s /b "C:\Program Files\Python*\python.exe" 2^>nul') do (
        echo   [OK] Encontrado em Program Files: %%i
        if not defined PYTHON_ENCONTRADO set "PYTHON_ENCONTRADO=%%i"
    )
)

if not defined PYTHON_ENCONTRADO (
    for /f "delims=" %%i in ('dir /s /b "C:\Python*\python.exe" 2^>nul') do (
        echo   [OK] Encontrado na raiz C:\: %%i
        if not defined PYTHON_ENCONTRADO set "PYTHON_ENCONTRADO=%%i"
    )
)

echo.
echo ========================================================
echo   RESULTADO FINAL
echo ========================================================
if defined PYTHON_ENCONTRADO (
    echo Python localizado com sucesso:
    echo   "%PYTHON_ENCONTRADO%"
    echo.
    "%PYTHON_ENCONTRADO%" --version
    echo.
    if exist "main.py" (
        set /p ABRIR="Deseja iniciar o sistema (main.py) agora usando este Python? (S/N): "
        if /i "%ABRIR%"=="S" (
            echo Iniciando sistema...
            "%PYTHON_ENCONTRADO%" main.py
        )
    ) else (
        echo Dica: Coloque este arquivo .bat na mesma pasta do main.py para abrir o sistema direto!
    )
) else (
    echo [AVISO] Nenhuma instalacao do Python foi encontrada neste computador.
    echo.
    echo Para resolver:
    echo   1. Acesse https://www.python.org/downloads/
    echo   2. Baixe o Python 3.12 e marque a opcao "Add python.exe to PATH"
    echo   3. Instale as bibliotecas: pip install customtkinter reportlab
)

echo.
pause
