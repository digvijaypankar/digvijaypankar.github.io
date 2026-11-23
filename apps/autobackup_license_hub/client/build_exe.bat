@echo off
title Building AutoBackup Copier (.EXE)
echo =====================================================================
echo  BUILDING AUTOBACKUP COPIER WITH PYINSTALLER
echo  Project: AutoBackup Copier & Central License Client
echo  Author:  Digvijay Satappa Pankar
echo =====================================================================

python --version >nul 2>&1
if %errorlevel% neq 0 (
    set PYTHON_EXE="C:\Users\%USERNAME%\AppData\Local\Programs\Python\Python314\python.exe"
) else (
    set PYTHON_EXE=python
)

echo Using Python: %PYTHON_EXE%

echo Installing Dependencies...
%PYTHON_EXE% -m pip install -r requirements.txt

echo.
echo Compiling Standalone Executable...
%PYTHON_EXE% -m PyInstaller ^
    --noconfirm ^
    --onefile ^
    --windowed ^
    --name "AutoBackupCopier" ^
    --add-data "config.json;." ^
    --hidden-import "requests" ^
    --hidden-import "customtkinter" ^
    main.py

echo.
if %errorlevel% equ 0 (
    echo [SUCCESS] Build finished! Output: dist\AutoBackupCopier.exe
) else (
    echo [ERROR] Build failed. Check logs above.
)

pause
