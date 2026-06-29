$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$projectRoot = Split-Path -Parent $root
$source = Join-Path $projectRoot "src\video_tool_app.py"
$bin = Join-Path $root "bin"
$dist = Join-Path $root "dist"
$assets = Join-Path $projectRoot "assets"
$icon = Join-Path $assets "video2mp3.ico"

if (!(Test-Path (Join-Path $bin "ffmpeg.exe"))) {
    throw "Missing portable-folder-version\bin\ffmpeg.exe"
}

if (!(Test-Path (Join-Path $bin "ffprobe.exe"))) {
    throw "Missing portable-folder-version\bin\ffprobe.exe"
}

if (!(Test-Path $icon)) {
    throw "Missing assets\video2mp3.ico"
}

python -m PyInstaller `
    --noconfirm `
    --clean `
    --onedir `
    --windowed `
    --name "Video2MP3" `
    --icon $icon `
    --add-data "$bin;bin" `
    --add-data "$assets;assets" `
    --distpath $dist `
    --workpath (Join-Path $root "build") `
    --specpath $root `
    $source

Write-Host "Built: $dist\Video2MP3\Video2MP3.exe"
