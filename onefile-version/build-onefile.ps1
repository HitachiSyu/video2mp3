$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$projectRoot = Split-Path -Parent $root
$source = Join-Path $projectRoot "src\video_tool_app.py"
$bin = Join-Path $root "bin"

if (!(Test-Path (Join-Path $bin "ffmpeg.exe"))) {
    throw "Missing onefile-version\bin\ffmpeg.exe"
}

if (!(Test-Path (Join-Path $bin "ffprobe.exe"))) {
    throw "Missing onefile-version\bin\ffprobe.exe"
}

python -m PyInstaller `
    --noconfirm `
    --clean `
    --onefile `
    --windowed `
    --name "Video2MP3" `
    --add-data "$bin;bin" `
    --distpath (Join-Path $root "dist") `
    --workpath (Join-Path $root "build") `
    --specpath $root `
    $source

Write-Host "Built: $root\dist\Video2MP3.exe"
