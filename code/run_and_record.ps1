# run_and_record.ps1
$proj = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $proj

# venv python
$venvPython = Join-Path $proj "venv\Scripts\python.exe"
if (-Not (Test-Path $venvPython)) {
    Write-Error "venv python not found at $venvPython. Activate your venv or adjust path."
    exit 1
}

# try to get imageio-ffmpeg exe via python
$ffmpegExe = & $venvPython -c "import imageio_ffmpeg as i; print(i.get_ffmpeg_exe())" 2>$null
if ($LASTEXITCODE -ne 0 -or -not $ffmpegExe) {
    Write-Host "imageio-ffmpeg not found. Falling back to system ffmpeg if present."
    $ffmpegExe = "ffmpeg"
}

# recording file
$recFile = Join-Path $proj "recording.mp4"
$logFile = Join-Path $proj "run_log.txt"

# start recording (gdigrab desktop) if ffmpeg exe available
$ffmpegProcess = $null
try {
    $ffmpegArgs = "-y -f gdigrab -framerate 15 -i desktop -pix_fmt yuv420p `"$recFile`""
    Write-Host "Starting recorder: $ffmpegExe $ffmpegArgs"
    $ffmpegProcess = Start-Process -FilePath $ffmpegExe -ArgumentList $ffmpegArgs -WindowStyle Hidden -PassThru
    Start-Sleep -Milliseconds 800
} catch {
    Write-Warning "Couldn't start ffmpeg recorder: $_. Will still run pipeline and create textual log."
    $ffmpegProcess = $null
}

# Run pipeline
Remove-Item -Path $logFile -ErrorAction SilentlyContinue
Write-Host "Running pipeline and logging to $logFile ..."
& $venvPython 1_extract_audio.py --input ".\ssvid.net--Gachiakuta-Episode-1-SUBDUB-The-Sphere (online-video-cutter.com).mp4" --outdir .\output *>> $logFile
& $venvPython 2_detect_speech_timestamps.py --input_wav .\output\extracted_audio.wav --out .\output\segments.json --method energy --energy_ratio 0.6 *>> $logFile
& $venvPython 3_segment_audio.py --input_wav .\output\extracted_audio.wav --segments_json .\output\segments.json --outdir .\output *>> $logFile

Write-Host "Pipeline finished. stopping recorder if running..."
if ($ffmpegProcess -ne $null) {
    try {
        # politely ask ffmpeg to stop by sending WM_CLOSE, else kill
        $ffmpegProcess.CloseMainWindow() | Out-Null
        Start-Sleep -Seconds 1
        if (!$ffmpegProcess.HasExited) {
            $ffmpegProcess.Kill()
        }
    } catch {
        Write-Warning "Could not stop ffmpeg gracefully; killing..."
        try { $ffmpegProcess.Kill() } catch {}
    }
}

Write-Host "Done. Recording: $recFile (if created). Log: $logFile"
