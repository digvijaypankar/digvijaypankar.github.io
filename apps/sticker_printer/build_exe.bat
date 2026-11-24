@echo off
title Building Sticker Printing Software (.EXE)
echo =====================================================================
echo  BUILDING STICKER PRINTING SOFTWARE WITH PYINSTALLER
echo  Project: Sticker Printing Software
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
    --name "StickerPrinter" ^
    --add-data "config.json;." ^
    --add-data "sample_stickers.xlsx;." ^
    --hidden-import "openpyxl" ^
    --hidden-import "pandas" ^
    --hidden-import "barcode" ^
    --hidden-import "PIL" ^
    --hidden-import "pyodbc" ^
    --hidden-import "win32print" ^
    --hidden-import "win32ui" ^
    --hidden-import "customtkinter" ^
    main.py

echo.
if %errorlevel% equ 0 (
    echo [SUCCESS] Build finished! Output: dist\StickerPrinter.exe
) else (
    echo [ERROR] Build failed. Check logs above.
)

pause
