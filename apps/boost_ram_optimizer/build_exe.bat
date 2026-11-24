@echo off
title Building Boost & RAM Free Software (.EXE)
echo =====================================================================
echo  BUILDING STANDALONE WINDOWS EXECUTABLE WITH PYINSTALLER
echo  Project: Boost & RAM Free Software
echo  Author:  Digvijay Satappa Pankar
echo =====================================================================

REM Ensure Python is available
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Python not found on PATH. Checking default Python path...
    set PYTHON_EXE="C:\Users\%USERNAME%\AppData\Local\Programs\Python\Python314\python.exe"
) else (
    set PYTHON_EXE=python
)

echo Using Python: %PYTHON_EXE%

echo Installing/Verifying Dependencies...
%PYTHON_EXE% -m pip install -r requirements.txt

echo.
echo Running PyInstaller Standalone Build (--uac-admin --onefile --noconsole)...
%PYTHON_EXE% -m PyInstaller ^
    --noconfirm ^
    --onefile ^
    --windowed ^
    --uac-admin ^
    --name "BoostRAMOptimizer" ^
    --add-data "config.json;." ^
    --hidden-import "psutil" ^
    --hidden-import "pystray" ^
    --hidden-import "PIL" ^
    --hidden-import "customtkinter" ^
    --hidden-import "win32event" ^
    --hidden-import "win32api" ^
    --hidden-import "win32gui" ^
    main.py

echo.
if %errorlevel% equ 0 (
    echo [SUCCESS] Build finished! Executable located at: dist\BoostRAMOptimizer.exe
) else (
    echo [ERROR] Build failed. Review error output above.
)

pause
