$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

# Preserve a stable source directory so installed links and local model files survive updates.
$hubRoot = if ($env:SKILL_HUB_ROOT) { $env:SKILL_HUB_ROOT } else { Join-Path $env:LOCALAPPDATA 'SkillHub' }
$source = Join-Path $hubRoot 'source'
$manifestPath = Join-Path $hubRoot 'manifest.json'
$stage = Join-Path ([IO.Path]::GetTempPath()) ('skill-hub-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $stage, $source -Force | Out-Null

function Resolve-ManagedFile([string]$relative) {
    $base = [IO.Path]::GetFullPath($source).TrimEnd('\') + '\'
    $path = [IO.Path]::GetFullPath((Join-Path $source $relative))
    if (-not $path.StartsWith($base, [StringComparison]::OrdinalIgnoreCase)) {
        throw "Invalid managed path: $relative"
    }
    return $path
}

try {
    $revision = $env:SKILL_HUB_REVISION
    if (-not $revision) {
        $ref = Invoke-WebRequest -UseBasicParsing -Uri 'https://github.com/huhu946/skill-hub.git/info/refs?service=git-upload-pack' -UserAgent 'SkillHub' -Headers @{'Cache-Control'='no-cache'}
        $refs = if ($ref.Content -is [byte[]]) { [Text.Encoding]::ASCII.GetString($ref.Content) } else { [string]$ref.Content }
        $revision = [regex]::Match($refs, '([0-9a-f]{40}) refs/heads/main').Groups[1].Value
    }
    if ($revision -notmatch '^[0-9a-f]{40}$') { throw 'Invalid GitHub revision.' }
    Write-Host "Downloading Skill Hub revision $($revision.Substring(0, 7))..."
    $archive = Join-Path $stage 'skills.zip'
    Invoke-WebRequest -UseBasicParsing -Uri "https://github.com/huhu946/skill-hub/archive/$revision.zip" -OutFile $archive
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    [IO.Compression.ZipFile]::ExtractToDirectory($archive, $stage)
    $snapshot = Join-Path $stage "skill-hub-$revision"
    if (-not (Test-Path -LiteralPath (Join-Path $snapshot 'install-skills.ps1') -PathType Leaf)) {
        throw 'Downloaded archive does not contain the installer.'
    }

    $oldFiles = @{}
    if (Test-Path -LiteralPath $manifestPath) {
        $previousManifest = Get-Content -LiteralPath $manifestPath -Raw | ConvertFrom-Json
        foreach ($entry in $previousManifest) {
            $oldFiles[$entry.Path] = $entry.Hash
        }
    }
    $newFiles = @{}
    Get-ChildItem -LiteralPath $snapshot -Recurse -File -Force | ForEach-Object {
        $relative = $_.FullName.Substring($snapshot.Length + 1)
        $newFiles[$relative] = (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash
    }

    # Check all managed paths before writing. Keep edits made on this computer.
    $changedPaths = @($oldFiles.Keys) + @($newFiles.Keys) | Sort-Object -Unique
    foreach ($relative in $changedPaths) {
        $target = Resolve-ManagedFile $relative
        if (Test-Path -LiteralPath $target -PathType Leaf) {
            $current = (Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash
            if ($current -ne $oldFiles[$relative] -and $current -ne $newFiles[$relative]) {
                throw "Local edit detected. Back up or merge this file before syncing: $target"
            }
        }
    }

    foreach ($relative in $newFiles.Keys) {
        $target = Resolve-ManagedFile $relative
        New-Item -ItemType Directory -Path (Split-Path -Parent $target) -Force | Out-Null
        Copy-Item -LiteralPath (Join-Path $snapshot $relative) -Destination $target -Force
    }
    foreach ($relative in $oldFiles.Keys) {
        if (-not $newFiles.ContainsKey($relative)) {
            $target = Resolve-ManagedFile $relative
            if (Test-Path -LiteralPath $target -PathType Leaf) {
                Remove-Item -LiteralPath $target
            }
        }
    }
    @($newFiles.GetEnumerator() | ForEach-Object {
        [pscustomobject]@{Path=$_.Key; Hash=$_.Value}
    }) | ConvertTo-Json -Depth 3 | Set-Content -LiteralPath $manifestPath -Encoding UTF8

    & (Join-Path $source 'install-skills.ps1')
    $codexRoot = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $env:USERPROFILE '.codex' }
    $skills = @(Get-ChildItem -LiteralPath $source -Directory | Where-Object {
        Test-Path -LiteralPath (Join-Path $_.FullName 'SKILL.md') -PathType Leaf
    })
    $conflicts = @()
    foreach ($skill in $skills) {
        $installed = Join-Path (Join-Path $codexRoot 'skills') $skill.Name
        $link = Get-Item -LiteralPath $installed -ErrorAction SilentlyContinue
        if ($link.Target -ne $skill.FullName) {
            $conflicts += $skill.Name
        } elseif (-not (Test-Path -LiteralPath (Join-Path $installed 'SKILL.md') -PathType Leaf)) {
            throw "Skill verification failed: $installed"
        }
    }
    if ($conflicts.Count -gt 0) {
        Write-Warning ("Existing installations were preserved: " + ($conflicts -join ', '))
        Write-Warning "Archive synced to $source. Resolve these existing installations separately."
        exit 2
    }
    Write-Host "Success: $($skills.Count) skills installed or synced. Open a new Codex chat."
} finally {
    # stage is a unique directory generated above, and never contains user data.
    if (Test-Path -LiteralPath $stage) {
        $resolvedStage = (Resolve-Path -LiteralPath $stage).Path
        $tempRoot = [IO.Path]::GetFullPath([IO.Path]::GetTempPath()).TrimEnd('\') + '\'
        if ($resolvedStage.StartsWith($tempRoot, [StringComparison]::OrdinalIgnoreCase) -and
            (Split-Path -Leaf $resolvedStage) -like 'skill-hub-*') {
            Remove-Item -LiteralPath $resolvedStage -Recurse -Force
        }
    }
}
