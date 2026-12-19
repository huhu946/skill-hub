@echo off
setlocal
title Skill Hub - Install or Sync
set "PSModulePath=%SystemRoot%\System32\WindowsPowerShell\v1.0\Modules"
powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "$ErrorActionPreference='Stop'; $ProgressPreference='SilentlyContinue'; $p=Join-Path ([IO.Path]::GetTempPath()) ('skill-hub-sync-'+[guid]::NewGuid().ToString('N')+'.ps1'); try { $ref=Invoke-RestMethod -UseBasicParsing ('https://api.github.com/repos/huhu946/skill-hub/git/ref/heads/main?refresh='+[guid]::NewGuid().ToString('N')) -UserAgent 'SkillHub' -Headers @{'Cache-Control'='no-cache'}; $sha=$ref.object.sha; if ($sha -notmatch '^[0-9a-f]{40}$') { throw 'Invalid GitHub revision.' }; $env:SKILL_HUB_REVISION=$sha; Invoke-WebRequest -UseBasicParsing ('https://raw.githubusercontent.com/huhu946/skill-hub/'+$sha+'/sync-skills.ps1') -OutFile $p; & $p; exit $LASTEXITCODE } catch { Write-Error $_; exit 1 } finally { if (Test-Path -LiteralPath $p) { Remove-Item -LiteralPath $p -Force } }"
set "RESULT=%ERRORLEVEL%"
echo.
if not "%RESULT%"=="0" echo Please review the message above. Exit code %RESULT%.
if not defined SKILL_HUB_NO_PAUSE pause
exit /b %RESULT%
