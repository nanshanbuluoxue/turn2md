@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"

rem ============================================================
rem  Turn2MD Windows 安装程序一键构建脚本 (PyInstaller + Inno Setup)
rem ============================================================

set "PYTHON_EXE="
if defined CONDA_PREFIX if exist "%CONDA_PREFIX%\python.exe" set "PYTHON_EXE=%CONDA_PREFIX%\python.exe"
if not defined PYTHON_EXE if defined CONDA_PYTHON_EXE if exist "%CONDA_PYTHON_EXE%" set "PYTHON_EXE=%CONDA_PYTHON_EXE%"
if not defined PYTHON_EXE if exist "D:\appliaction\anaconda\python.exe" set "PYTHON_EXE=D:\appliaction\anaconda\python.exe"
if not defined PYTHON_EXE if exist "%USERPROFILE%\anaconda3\python.exe" set "PYTHON_EXE=%USERPROFILE%\anaconda3\python.exe"
if not defined PYTHON_EXE if exist "%USERPROFILE%\miniconda3\python.exe" set "PYTHON_EXE=%USERPROFILE%\miniconda3\python.exe"

if not defined PYTHON_EXE (
    for /f "delims=" %%P in ('where python 2^>nul') do (
        if not defined PYTHON_EXE (
            "%%P" -c "import sys" >nul 2>nul
            if not errorlevel 1 set "PYTHON_EXE=%%P"
        )
    )
)

if not defined PYTHON_EXE goto :nopython

echo [1/5] Using Python: %PYTHON_EXE%
"%PYTHON_EXE%" -m pip install -r requirements-build.txt
if errorlevel 1 goto :error

echo.
echo [2/5] Checking brand icons and wizard graphics...
if not exist "assets\turn2md.ico" (
    "%PYTHON_EXE%" scripts\generate_icon.py
    if errorlevel 1 goto :error
)

echo.
echo [3/5] Running unit tests...
"%PYTHON_EXE%" -m unittest discover -s tests -v
if errorlevel 1 goto :error

echo.
echo [4/5] Building application bundle with PyInstaller...
"%PYTHON_EXE%" -m PyInstaller --noconfirm --clean Turn2MD.spec
if errorlevel 1 goto :error

if /i "%~1"=="--app-only" (
    echo.
    echo App bundle built: %CD%\dist\Turn2MD\Turn2MD.exe
    exit /b 0
)

echo.
echo [5/5] Building Windows installer with Inno Setup 6...
set "ISCC_EXE="
if exist "%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe" set "ISCC_EXE=%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe"
if not defined ISCC_EXE if exist "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" set "ISCC_EXE=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if not defined ISCC_EXE if exist "%ProgramFiles%\Inno Setup 6\ISCC.exe" set "ISCC_EXE=%ProgramFiles%\Inno Setup 6\ISCC.exe"
if not defined ISCC_EXE (
    for /f "delims=" %%I in ('where ISCC.exe 2^>nul') do (
        if not defined ISCC_EXE set "ISCC_EXE=%%I"
    )
)

if not defined ISCC_EXE goto :noinno

"%ISCC_EXE%" "installer\Turn2MD.iss"
if errorlevel 1 goto :error

echo.
echo ============================================================
echo Build succeeded!
echo   App folder : %CD%\dist\Turn2MD\Turn2MD.exe
echo   Installer  : %CD%\release\Turn2MD-Setup-2.0.0.exe
echo ============================================================
if /i not "%~1"=="--no-pause" pause
exit /b 0

:nopython
echo.
echo [ERROR] No usable Python installation was found.
echo Install Python 3.10+ from https://www.python.org/downloads/ and try again.
if /i not "%~1"=="--no-pause" pause
exit /b 1

:noinno
echo.
echo [ERROR] Inno Setup 6 (ISCC.exe) was not found.
echo Install it with: winget install --id JRSoftware.InnoSetup --scope user
echo Or download from: https://jrsoftware.org/isdl.php
echo.
echo Note: The PyInstaller app bundle is already ready at:
echo   %CD%\dist\Turn2MD\Turn2MD.exe
if /i not "%~1"=="--no-pause" pause
exit /b 1

:error
echo.
echo [ERROR] Build failed.
if /i not "%~1"=="--no-pause" pause
exit /b 1
