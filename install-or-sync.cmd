@echo off
setlocal
title Skill Hub - Install or Sync
set "PSModulePath=%SystemRoot%\System32\WindowsPowerShell\v1.0\Modules"
powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "$ErrorActionPreference='Stop'; $ProgressPreference='SilentlyContinue'; $p=Join-Path ([IO.Path]::GetTempPath()) ('skill-hub-sync-'+[guid]::NewGuid().ToString('N')+'.ps1'); try { $ref=Invoke-WebRequest -UseBasicParsing 'https://github.com/huhu946/skill-hub.git/info/refs?service=git-upload-pack' -UserAgent 'SkillHub' -Headers @{'Cache-Control'='no-cache'}; $refs=if ($ref.Content -is [byte[]]) {[Text.Encoding]::ASCII.GetString($ref.Content)} else {[string]$ref.Content}; $sha=[regex]::Match($refs,'([0-9a-f]{40}) refs/heads/main').Groups[1].Value; if ($sha -notmatch '^[0-9a-f]{40}$') { throw 'Invalid GitHub revision.' }; $env:SKILL_HUB_REVISION=$sha; Invoke-WebRequest -UseBasicParsing ('https://raw.githubusercontent.com/huhu946/skill-hub/'+$sha+'/sync-skills.ps1') -OutFile $p; & $p; exit $LASTEXITCODE } catch { Write-Error $_; exit 1 } finally { if (Test-Path -LiteralPath $p) { Remove-Item -LiteralPath $p -Force } }"
set "RESULT=%ERRORLEVEL%"
echo.
if not "%RESULT%"=="0" echo Please review the message above. Exit code %RESULT%.
if not defined SKILL_HUB_NO_PAUSE pause
exit /b %RESULT%
