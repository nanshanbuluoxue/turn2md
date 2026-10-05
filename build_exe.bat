@echo off
setlocal
cd /d "%~dp0"

rem Locate a real Python executable.  The WindowsApps python.exe is only a
rem Microsoft Store placeholder, so do not rely on the PATH entry alone.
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

echo Using Python: %PYTHON_EXE%
"%PYTHON_EXE%" -m pip install -r requirements-build.txt
if errorlevel 1 goto :error
"%PYTHON_EXE%" -m PyInstaller --noconfirm --clean --onefile --windowed --name Turn2MD turn2md_gui.pyw
if errorlevel 1 goto :error
echo.
echo Build succeeded: %CD%\dist\Turn2MD.exe
pause
exit /b 0

:nopython
echo.
echo No usable Python installation was found.
echo You can still run the already-built program at:
echo %CD%\dist\Turn2MD.exe
echo.
echo To rebuild it, install Python from https://www.python.org/downloads/
echo and select "Add python.exe to PATH" during installation.
pause
exit /b 1

:error
echo.
echo Build failed.
pause
exit /b 1
