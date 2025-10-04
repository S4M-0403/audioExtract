# 3_segment_audio.py
import argparse, json
from pathlib import Path
from pydub import AudioSegment
import math

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input_wav", required=True)
    parser.add_argument("--segments_json", required=True)
    parser.add_argument("--outdir", default="./output")
    args = parser.parse_args()

    wav = Path(args.input_wav)
    segj = Path(args.segments_json)
    outdir = Path(args.outdir)
    segdir = outdir / "segments"
    segdir.mkdir(parents=True, exist_ok=True)

    audio = AudioSegment.from_wav(str(wav))
    with open(segj, "r") as f:
        segments = json.load(f)

    for i, s in enumerate(segments, start=1):
        start_ms = int(round(s["start"] * 1000))
        end_ms = int(round(s["end"] * 1000))
        chunk = audio[start_ms:end_ms]
        fname = segdir / f"segment_{i:02d}.wav"
        chunk.export(str(fname), format="wav")
        print("Wrote", fname)

if __name__ == "__main__":
    main()
