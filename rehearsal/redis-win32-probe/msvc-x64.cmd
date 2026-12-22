@echo off
setlocal
if not exist "%VSROOT%\Common7\Tools\VsDevCmd.bat" exit /b 2
call "%VSROOT%\Common7\Tools\VsDevCmd.bat" -no_logo -arch=amd64 -host_arch=amd64
if errorlevel 1 exit /b 3
if /I not "%VSCMD_ARG_TGT_ARCH%"=="x64" if /I not "%VSCMD_ARG_TGT_ARCH%"=="amd64" exit /b 4
python -B "%~dp0probe.py"
exit /b %errorlevel%
