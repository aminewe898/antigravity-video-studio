param(
    [Parameter(Mandatory = $true)]
    [string]$VideoPath,

    [Parameter(Mandatory = $false)]
    [string]$OutDir = "qa",

    [Parameter(Mandatory = $false)]
    [int]$Cols = 3,

    [Parameter(Mandatory = $false)]
    [int]$Rows = 3
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path $VideoPath)) {
    Write-Error "Video file not found: $VideoPath"
    exit 1
}

New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
$resolvedVideo = (Resolve-Path $VideoPath).Path
$resolvedOut = (Resolve-Path $OutDir).Path

Write-Output "=== 1. FFPROBE METADATA ==="
$probeJson = & ffprobe -v error -print_format json -show_format -show_streams $resolvedVideo
if ($LASTEXITCODE -ne 0) { Write-Error "ffprobe failed"; exit 1 }
$probe = $probeJson | ConvertFrom-Json

$vStream = $probe.streams | Where-Object { $_.codec_type -eq "video" } | Select-Object -First 1
$aStream = $probe.streams | Where-Object { $_.codec_type -eq "audio" } | Select-Object -First 1

if (-not $vStream) {
    Write-Error "QA FAIL: No video stream found."
    exit 1
}

$duration = [double]$probe.format.duration
Write-Output ("File      : {0}" -f $resolvedVideo)
Write-Output ("Size (KB) : {0:N1}" -f ([double]$probe.format.size / 1024.0))
Write-Output ("Duration  : {0:N3}s" -f $duration)
Write-Output ("Video     : {0} {1}x{2} @ {3} fps, pix_fmt={4}, color_range={5}" -f $vStream.codec_name, $vStream.width, $vStream.height, $vStream.avg_frame_rate, $vStream.pix_fmt, $vStream.color_range)
if ($aStream) {
    Write-Output ("Audio     : {0} {1} Hz, {2} ch, bit_rate={3}" -f $aStream.codec_name, $aStream.sample_rate, $aStream.channels, $aStream.bit_rate)
} else {
    Write-Output "Audio     : NONE"
}

Write-Output "`n=== 2. CONTACT SHEET ($Cols x $Rows) ==="
$tiles = $Cols * $Rows
$fpsSample = if ($duration -gt 0.2) { [math]::Round($tiles / $duration, 4) } else { 1 }
$contactSheet = Join-Path $resolvedOut "contact_sheet.png"

$prevPref = $ErrorActionPreference
$ErrorActionPreference = "Continue"
& ffmpeg -y -v error -i $resolvedVideo -vf ("fps={0},scale=640:-1,tile={1}x{2}" -f $fpsSample, $Cols, $Rows) -frames:v 1 $contactSheet
$sheetExit = $LASTEXITCODE
$ErrorActionPreference = $prevPref

if ($sheetExit -ne 0 -or -not (Test-Path $contactSheet)) {
    Write-Error "QA FAIL: Could not generate contact sheet."
    exit 1
}
Write-Output ("Contact sheet: {0}" -f $contactSheet)

Write-Output "`n=== 3. MOTION / NON-STATIC CHECK ==="
$t1 = [math]::Round($duration * 0.15, 3)
$t2 = [math]::Round($duration * 0.55, 3)
$t3 = [math]::Round($duration * 0.85, 3)
$f1 = Join-Path $resolvedOut "qa_frame_1.png"
$f2 = Join-Path $resolvedOut "qa_frame_2.png"
$f3 = Join-Path $resolvedOut "qa_frame_3.png"

$ErrorActionPreference = "Continue"
& ffmpeg -y -v error -ss $t1 -i $resolvedVideo -frames:v 1 $f1
& ffmpeg -y -v error -ss $t2 -i $resolvedVideo -frames:v 1 $f2
& ffmpeg -y -v error -ss $t3 -i $resolvedVideo -frames:v 1 $f3

$ssimRaw12 = & ffmpeg -hide_banner -i $f1 -i $f2 -lavfi "ssim" -f null - 2>&1
$ssimRaw23 = & ffmpeg -hide_banner -i $f2 -i $f3 -lavfi "ssim" -f null - 2>&1
$ErrorActionPreference = $prevPref

$ssimLine12 = ($ssimRaw12 | Select-String "All:" | Select-Object -Last 1).ToString().Trim()
$ssimLine23 = ($ssimRaw23 | Select-String "All:" | Select-Object -Last 1).ToString().Trim()
Write-Output ("SSIM (t={0}s vs t={1}s): {2}" -f $t1, $t2, $ssimLine12)
Write-Output ("SSIM (t={0}s vs t={1}s): {2}" -f $t2, $t3, $ssimLine23)

if ($ssimLine12 -match "All:1\.000000" -and $ssimLine23 -match "All:1\.000000") {
    Write-Error "QA FAIL: Video appears completely static (SSIM = 1.000000 across sampled timestamps)."
    exit 2
}

Write-Output "`n=== QA PASS: Stream valid, motion confirmed, contact sheet ready ==="
