param(
    [Parameter(Mandatory = $true)]
    [string]$InputMedia,

    [Parameter(Mandatory = $true)]
    [string]$OutSrt,

    [Parameter(Mandatory = $false)]
    [string]$Model = "ggml-base.bin"
)

$ErrorActionPreference = "Stop"
$modelDir = Join-Path $env:USERPROFILE "video-studio-assets\whisper"
New-Item -ItemType Directory -Force -Path $modelDir | Out-Null
$modelPath = Join-Path $modelDir $Model

if (-not (Test-Path $modelPath)) {
    $url = "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/$Model"
    Write-Output "[auto_captions] Downloading Whisper model ($Model, ~142 MB) to $modelPath..."
    Invoke-WebRequest -Uri $url -OutFile $modelPath -UseBasicParsing
}

# Escape Windows path for FFmpeg 9 whisper filter
$escModel = ($modelPath -replace "\\", "/") -replace ":", "\:"
$escOut = ((Resolve-Path (Split-Path $OutSrt -Parent) -ErrorAction SilentlyContinue) | ForEach-Object { $_.Path })
if (-not $escOut) {
    New-Item -ItemType Directory -Force -Path (Split-Path $OutSrt -Parent) | Out-Null
    $escOut = (Resolve-Path (Split-Path $OutSrt -Parent)).Path
}
$fullSrt = Join-Path $escOut (Split-Path $OutSrt -Leaf)
$escSrt = ($fullSrt -replace "\\", "/") -replace ":", "\:"

& ffmpeg -y -v warning -i $InputMedia -vn -af "whisper=model='$escModel':destination='$escSrt':format=srt" -f null -
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
Write-Output "CAPTIONS_OK: $fullSrt"
