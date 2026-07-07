param(
    [string]$DownloadUrl = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip",
    [switch]$Force
)

$ErrorActionPreference = "Stop"

$scriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$projectRoot = Split-Path -Parent $scriptRoot
$tmpRoot = Join-Path $projectRoot "tmp\ffmpeg-setup"
$zipPath = Join-Path $tmpRoot "ffmpeg-release-essentials.zip"
$extractRoot = Join-Path $tmpRoot "extract"

$portableBin = Join-Path $projectRoot "portable-folder-version\bin"
$onefileBin = Join-Path $projectRoot "onefile-version\bin"

New-Item -ItemType Directory -Force -Path $tmpRoot, $extractRoot, $portableBin, $onefileBin | Out-Null

$hasDownload = (Test-Path $zipPath) -and ((Get-Item -LiteralPath $zipPath).Length -gt 0)

if ($Force -or !$hasDownload) {
    Write-Host "Downloading FFmpeg..."
    Write-Host $DownloadUrl
    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
    Invoke-WebRequest -Uri $DownloadUrl -OutFile $zipPath
} else {
    Write-Host "Using existing download: $zipPath"
}

Write-Host "Extracting FFmpeg..."
if (Test-Path $extractRoot) {
    Remove-Item -LiteralPath $extractRoot -Recurse -Force
}
New-Item -ItemType Directory -Force -Path $extractRoot | Out-Null
Expand-Archive -LiteralPath $zipPath -DestinationPath $extractRoot -Force

$ffmpeg = Get-ChildItem -LiteralPath $extractRoot -Recurse -Filter "ffmpeg.exe" | Select-Object -First 1
$ffprobe = Get-ChildItem -LiteralPath $extractRoot -Recurse -Filter "ffprobe.exe" | Select-Object -First 1

if (!$ffmpeg) {
    throw "ffmpeg.exe was not found in the downloaded archive."
}

if (!$ffprobe) {
    throw "ffprobe.exe was not found in the downloaded archive."
}

foreach ($bin in @($portableBin, $onefileBin)) {
    Copy-Item -LiteralPath $ffmpeg.FullName -Destination (Join-Path $bin "ffmpeg.exe") -Force
    Copy-Item -LiteralPath $ffprobe.FullName -Destination (Join-Path $bin "ffprobe.exe") -Force
}

Write-Host "FFmpeg is ready:"
Write-Host "  portable-folder-version\bin\ffmpeg.exe"
Write-Host "  portable-folder-version\bin\ffprobe.exe"
Write-Host "  onefile-version\bin\ffmpeg.exe"
Write-Host "  onefile-version\bin\ffprobe.exe"
