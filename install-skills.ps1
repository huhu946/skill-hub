$ErrorActionPreference = 'Stop'
$codexRoot = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $env:USERPROFILE '.codex' }
$skillRoot = Join-Path $codexRoot 'skills'
New-Item -ItemType Directory -Path $skillRoot -Force | Out-Null
Get-ChildItem -LiteralPath $PSScriptRoot -Directory | Where-Object {
    Test-Path -LiteralPath (Join-Path $_.FullName 'SKILL.md') -PathType Leaf
} | ForEach-Object {
    $destination = Join-Path $skillRoot $_.Name
    if (Test-Path -LiteralPath $destination) {
        Write-Output "Already exists: $destination"
    } else {
        New-Item -ItemType Junction -Path $destination -Target $_.FullName | Out-Null
        Write-Output "Installed: $($_.Name)"
    }
}
