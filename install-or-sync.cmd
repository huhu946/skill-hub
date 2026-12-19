@echo off
setlocal
title Skill Hub - Install or Sync
powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "$ErrorActionPreference='Stop'; $ProgressPreference='SilentlyContinue'; $p=Join-Path ([IO.Path]::GetTempPath()) ('skill-hub-sync-'+[guid]::NewGuid().ToString('N')+'.ps1'); try { Invoke-WebRequest -UseBasicParsing 'https://raw.githubusercontent.com/huhu946/skill-hub/main/sync-skills.ps1' -OutFile $p; & $p; exit $LASTEXITCODE } catch { Write-Error $_; exit 1 } finally { if (Test-Path -LiteralPath $p) { Remove-Item -LiteralPath $p -Force } }"
set "RESULT=%ERRORLEVEL%"
echo.
if not "%RESULT%"=="0" echo Please review the message above. Exit code %RESULT%.
if not defined SKILL_HUB_NO_PAUSE pause
exit /b %RESULT%
