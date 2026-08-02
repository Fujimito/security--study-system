@echo off
REM SecuLearn stopper. Kills whatever is listening on ports 8000 (backend) / 5173 (frontend).

title SecuLearn Stopper
echo Stopping SecuLearn...

powershell -NoProfile -Command ^
  "Get-NetTCPConnection -LocalPort 8000,5173 -State Listen -ErrorAction SilentlyContinue | " ^
  "ForEach-Object { Stop-Process -Id $_.OwningProcess -Force -ErrorAction SilentlyContinue }"

echo Stopped (no-op if nothing was running).
pause
