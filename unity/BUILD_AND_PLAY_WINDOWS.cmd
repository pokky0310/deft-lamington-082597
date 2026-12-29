@echo off
setlocal
cd /d "%~dp0" || exit /b 1
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File "%~dp0BUILD_AND_PLAY_WINDOWS.ps1" -ProjectPath "%CD%" %*
set "CODE=%ERRORLEVEL%"
if not "%CODE%"=="0" (
  echo.
  echo Build did not complete. See the message and log path above.
  pause
)
exit /b %CODE%
