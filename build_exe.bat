@echo off
setlocal
cd /d "%~dp0"
call "%~dp0build_installer.bat" %*
exit /b %errorlevel%
