# 1_extract_audio.py
import argparse
from pathlib import Path
import sys
import os
import numpy as np
import soundfile as sf

# try moviepy + imageio-ffmpeg
try:
    from moviepy.editor import AudioFileClip
    HAVE_MOVIEPY = True
except Exception:
    HAVE_MOVIEPY = False

try:
    import imageio_ffmpeg as iioff
    HAVE_IMAGEIO = True
except Exception:
    HAVE_IMAGEIO = False

def extract_with_moviepy(src, tmp_wav):
    clip = AudioFileClip(str(src))
    clip.write_audiofile(str(tmp_wav), verbose=False, logger=None)
    clip.close()
    return tmp_wav

def extract_with_imageio_ffmpeg(src, tmp_wav, sr=16000):
    if HAVE_IMAGEIO:
        exe = iioff.get_ffmpeg_exe()
    else:
        exe = "ffmpeg"  # fall back to system ffmpeg
    cmd = [exe, "-y", "-i", str(src), "-vn", "-ac", "1", "-ar", str(sr), "-acodec", "pcm_s16le", str(tmp_wav)]
    import subprocess
    subprocess.check_call(cmd)
    return tmp_wav

def resample_and_write(tmp_wav, out_wav, target_sr=16000):
    import librosa
    y, sr = librosa.load(tmp_wav, sr=None, mono=True)
    if sr != target_sr:
        y = librosa.resample(y, orig_sr=sr, target_sr=target_sr)
        sr = target_sr
    # normalize & write int16
    maxv = max(1e-9, abs(y).max())
    y = (y / maxv) * 0.95
    sf.write(out_wav, (y * 32767).astype('int16'), sr, subtype='PCM_16')
    return out_wav

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--outdir", default="./output")
    args = parser.parse_args()

    inp = Path(args.input)
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    tmp = outdir / "extracted_audio.tmp.wav"
    out_wav = outdir / "extracted_audio.wav"

    try:
        if HAVE_MOVIEPY:
            extract_with_moviepy(inp, tmp)
        else:
            extract_with_imageio_ffmpeg(inp, tmp, sr=16000)
    except Exception as e:
        print("Extraction failed:", e, file=sys.stderr)
        sys.exit(2)

    # try librosa resample if needed (librosa recommended)
    try:
        resample_and_write(tmp, out_wav, target_sr=16000)
    except Exception:
        # fallback: if tmp already 16k/mono pcm, just move
        os.replace(str(tmp), str(out_wav))

    print("Wrote:", out_wav)

if __name__ == "__main__":
    main()
