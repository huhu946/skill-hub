$ErrorActionPreference='Stop'
Set-Location "$PSScriptRoot\.."
$repo='stabilityai/stable-video-diffusion-img2vid'
$files=(Invoke-RestMethod "https://modelscope.cn/api/v1/models/$repo/repo/files?Recursive=true").Data.Files
$files | Where-Object Path -Match 'fp16.safetensors$|config.json$|model_index.json$|LICENSE|README.md' | ForEach-Object -Parallel {
    $file=$_.Path
    $target="models/svd/$file"
    [IO.Directory]::CreateDirectory((Join-Path $using:PWD (Split-Path $target))) | Out-Null
    if ((Test-Path $target) -and (Get-FileHash $target).Hash -eq $_.Sha256) {return}
    curl.exe -fLsS --retry 5 -C - -o "$target.part" "https://modelscope.cn/models/$using:repo/resolve/master/$file"
    if ($LASTEXITCODE -or (Get-Item "$target.part").Length -ne $_.Size -or (Get-FileHash "$target.part").Hash -ne $_.Sha256) {throw "Failed $file"}
    Move-Item "$target.part" $target -Force
    Write-Output "Verified $file"
} -ThrottleLimit 5
