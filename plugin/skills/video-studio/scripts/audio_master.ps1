param(
    [Parameter(Mandatory = $true)]
    [string]$MusicPath,

    [Parameter(Mandatory = $true)]
    [string]$LeadPath,

    [Parameter(Mandatory = $true)]
    [string]$OutWav,

    [Parameter(Mandatory = $false)]
    [double]$Duration = 0,

    [Parameter(Mandatory = $false)]
    [double]$MusicGain = 0.55
)

$ErrorActionPreference = "Stop"

$durTrim = if ($Duration -gt 0) { ",atrim=0:$Duration" } else { "" }
$graph = @"
[0:a]volume=$MusicGain,aformat=sample_rates=48000:channel_layouts=stereo[mus];
[1:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit=2[lead_sc][lead_mix];
[mus][lead_sc]sidechaincompress=threshold=0.03:ratio=5:attack=15:release=280:makeup=1[mus_ducked];
[mus_ducked][lead_mix]amix=inputs=2:duration=longest:normalize=0$durTrim,loudnorm=I=-14:TP=-1.0:LRA=9[aout]
"@

$tmpGraph = [System.IO.Path]::GetTempFileName()
[System.IO.File]::WriteAllText($tmpGraph, $graph, (New-Object System.Text.UTF8Encoding $false))

try {
    & ffmpeg -y -v error -i $MusicPath -i $LeadPath -/filter_complex $tmpGraph -map "[aout]" -ar 48000 -ac 2 -c:a pcm_s24le $OutWav
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    Write-Output "DUCKED_MASTER_OK: $OutWav"
} finally {
    Remove-Item $tmpGraph -ErrorAction SilentlyContinue
}
