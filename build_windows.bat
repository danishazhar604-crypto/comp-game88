@echo off
setlocal enabledelayedexpansion
echo ====================================================================
echo  LINK PATH - The Interactive Linked List Builder (Windows 64-bit)
echo  Automated Environment Setup, Testing & Standalone EXE Packaging
echo ====================================================================
echo.

REM 1. Verify Python 3.11+
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python 3.11+ was not found on PATH. Install Python 64-bit from python.org first.
    pause
    exit /b 1
)

REM 2. Create isolated virtual environment
if not exist ".venv" (
    echo [1/5] Creating virtual environment...
    python -m venv .venv
)
call .venv\Scripts\activate.bat

REM 3. Install dependencies
echo [2/5] Installing PySide6, PyInstaller, and pytest...
python -m pip install --upgrade pip
pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Failed to install dependencies.
    pause
    exit /b 1
)

REM 4. Run full automated unit test suite
echo [3/5] Running automated unit tests...
python -m unittest discover -s tests -v
if errorlevel 1 (
    echo [ERROR] Unit tests failed. Aborting build.
    pause
    exit /b 1
)

REM 5. Build standalone Windows portable folder + EXE via PyInstaller
echo [4/5] Building LinkedPath.exe and LinkedPath_Portable\...
if exist "dist" rmdir /s /q dist
if exist "build" rmdir /s /q build
pyinstaller --clean --noconfirm LinkedPath.spec
if errorlevel 1 (
    echo [ERROR] PyInstaller build failed.
    pause
    exit /b 1
)

REM 6. Create single-file LinkedPath.exe alongside portable folder & zip
copy /y "dist\LinkedPath_Portable\LinkedPath.exe" "dist\LinkedPath.exe" >nul
echo [5/5] Creating LinkedPath_Windows.zip...
powershell -NoProfile -Command "Compress-Archive -Path 'dist\LinkedPath_Portable\*' -DestinationPath 'dist\LinkedPath_Windows.zip' -Force"

REM Optional: Build LinkedPath_Setup.exe if Inno Setup is installed
where iscc >nul 2>&1
if not errorlevel 1 (
    echo [BONUS] Inno Setup detected! Building dist\LinkedPath_Setup.exe...
    iscc LinkedPath_Setup.iss
) else (
    echo [INFO] Inno Setup not found on PATH. To build LinkedPath_Setup.exe, install Inno Setup and compile LinkedPath_Setup.iss.
)

echo.
echo ====================================================================
echo  BUILD COMPLETE!
echo  - Portable Folder : dist\LinkedPath_Portable\LinkedPath.exe
echo  - Windows ZIP     : dist\LinkedPath_Windows.zip
echo ====================================================================
pause
