@echo off
setlocal EnableDelayedExpansion

:: Anchor working directory to repository root
cd /d "%~dp0"

echo =====================================================================
echo  CodeAlpha - Object Detection ^& Tracking Suite Launcher
echo =====================================================================

set "VENV_DIR=.venv"
set "PYTHON_EXE=%VENV_DIR%\Scripts\python.exe"
set "STAMP_FILE=%VENV_DIR%\.installed.stamp"

:: 1. Check if virtual environment already exists
if exist "%PYTHON_EXE%" (
    echo [OK] Virtual environment found at %VENV_DIR%
    goto :CHECK_DEPS
)

:: 2. Find a compatible base Python (3.10 - 3.12)
echo [SETUP] Searching for compatible Python (3.10, 3.11, or 3.12)...
set "PYTHON_CMD="

:: Check py -3.12
py -3.12 -c "import sys; sys.exit(0 if (3,10) <= sys.version_info[:2] <= (3,12) else 1)" >nul 2>&1
if !errorlevel! equ 0 (
    set "PYTHON_CMD=py -3.12"
    goto :FOUND_PYTHON
)

:: Check py -3.11
py -3.11 -c "import sys; sys.exit(0 if (3,10) <= sys.version_info[:2] <= (3,12) else 1)" >nul 2>&1
if !errorlevel! equ 0 (
    set "PYTHON_CMD=py -3.11"
    goto :FOUND_PYTHON
)

:: Check py -3.10
py -3.10 -c "import sys; sys.exit(0 if (3,10) <= sys.version_info[:2] <= (3,12) else 1)" >nul 2>&1
if !errorlevel! equ 0 (
    set "PYTHON_CMD=py -3.10"
    goto :FOUND_PYTHON
)

:: Check system python in PATH
python -c "import sys; sys.exit(0 if (3,10) <= sys.version_info[:2] <= (3,12) else 1)" >nul 2>&1
if !errorlevel! equ 0 (
    set "PYTHON_CMD=python"
    goto :FOUND_PYTHON
)

:: Check Program Files path for Python 3.12
if exist "%ProgramFiles%\Python312\python.exe" (
    "%ProgramFiles%\Python312\python.exe" -c "import sys; sys.exit(0 if (3,10) <= sys.version_info[:2] <= (3,12) else 1)" >nul 2>&1
    if !errorlevel! equ 0 (
        set "PYTHON_CMD=%ProgramFiles%\Python312\python.exe"
        goto :FOUND_PYTHON
    )
)

:: Check uv installed Python 3.12
if exist "%APPDATA%\uv\python\cpython-3.12-windows-x86_64-none\python.exe" (
    "%APPDATA%\uv\python\cpython-3.12-windows-x86_64-none\python.exe" -c "import sys; sys.exit(0 if (3,10) <= sys.version_info[:2] <= (3,12) else 1)" >nul 2>&1
    if !errorlevel! equ 0 (
        set "PYTHON_CMD=%APPDATA%\uv\python\cpython-3.12-windows-x86_64-none\python.exe"
        goto :FOUND_PYTHON
    )
)

:: If no compatible Python found, guide the user
echo.
echo [ERROR] No compatible Python 3.10, 3.11, or 3.12 installation was detected.
echo.
echo Please install Python 3.12 from:
echo   https://www.python.org/downloads/
echo.
echo CRITICAL: Ensure you check "Add python.exe to PATH" during installation.
echo.
pause
exit /b 1

:FOUND_PYTHON
echo [SETUP] Using base Python: !PYTHON_CMD!
echo [SETUP] Creating virtual environment in %VENV_DIR%...
!PYTHON_CMD! -m venv "%VENV_DIR%"
if !errorlevel! neq 0 (
    echo [ERROR] Failed to create virtual environment in %VENV_DIR%.
    pause
    exit /b 1
)

:CHECK_DEPS
if not exist "%PYTHON_EXE%" (
    echo [ERROR] Python executable not found at "%PYTHON_EXE%".
    pause
    exit /b 1
)

set "NEED_INSTALL=0"
if not exist "%STAMP_FILE%" (
    set "NEED_INSTALL=1"
) else (
    fc /b "requirements.txt" "%STAMP_FILE%" >nul 2>&1
    if !errorlevel! neq 0 (
        set "NEED_INSTALL=1"
    )
)

if "!NEED_INSTALL!"=="0" (
    echo [OK] Dependencies already up to date.
) else (
    echo [SETUP] Installing dependencies [this may take a few minutes on first run]...
    "%PYTHON_EXE%" -m pip install --upgrade pip --quiet
    "%PYTHON_EXE%" -m pip install -r "requirements.txt"
    if !errorlevel! neq 0 (
        echo.
        echo [ERROR] Failed to install dependencies from requirements.txt.
        echo Troubleshooting tips:
        echo 1. Check your internet connection.
        echo 2. Verify Python version is between 3.10 and 3.12.
        echo 3. Check for proxy or firewall restrictions.
        echo.
        pause
        exit /b 1
    )
    copy /y "requirements.txt" "%STAMP_FILE%" >nul
    echo [OK] Dependencies successfully installed and verified.
)

:: Pre-flight weights check
if exist "yolov8n.pt" (
    echo [INFO] Found local weights: yolov8n.pt
) else (
    echo [INFO] yolov8n.pt not found locally. Ultralytics will download weights automatically on first stream start.
)

:: Launch Application
echo [RUN] Launching Object Detection ^& Tracking Suite...
"%PYTHON_EXE%" "main.py"
set "APP_EXIT_CODE=!errorlevel!"

if !APP_EXIT_CODE! neq 0 (
    echo.
    echo [ERROR] Application exited with error code !APP_EXIT_CODE!. Check app.log for details.
    pause
    exit /b !APP_EXIT_CODE!
)

exit /b 0
