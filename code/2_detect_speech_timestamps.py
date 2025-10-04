# 2_detect_speech_timestamps.py
import argparse, json
from pathlib import Path
import numpy as np
import soundfile as sf

# optional webrtcvad
try:
    import webrtcvad
    HAVE_VAD = True
except Exception:
    HAVE_VAD = False

# energy detection
def energy_detect(wav_path, sr=16000, frame_ms=30, hop_ms=30, energy_ratio=0.6, min_speech_sec=0.2):
    try:
        import librosa
        y, _ = librosa.load(wav_path, sr=sr, mono=True)
        frame_len = int(frame_ms/1000 * sr)
        hop_len = int(hop_ms/1000 * sr)
        rms = librosa.feature.rms(y=y, frame_length=frame_len, hop_length=hop_len)[0]
        rms_norm = rms / (rms.max() + 1e-12)
    except Exception:
        y, _ = sf.read(wav_path, dtype='float32')
        if y.ndim > 1:
            y = y.mean(axis=1)
        frame_len = int(frame_ms/1000 * sr)
        hop_len = int(hop_ms/1000 * sr)
        if hop_len <= 0:
            hop_len = frame_len
        rms = []
        for i in range(0, max(1, len(y) - frame_len + 1), hop_len):
            frm = y[i:i+frame_len]
            rms.append((frm**2).mean()**0.5)
        rms = np.array(rms)
        rms_norm = rms / (rms.max() + 1e-12)

    th = energy_ratio * np.median(rms_norm)
    voiced = rms_norm > th
    segments = []
    start = None
    t_per_hop = (hop_len if 'hop_len' in locals() else frame_len) / sr
    for i, v in enumerate(voiced):
        t = i * t_per_hop
        if v and start is None:
            start = t
        elif (not v) and start is not None:
            end = t
            if end - start >= min_speech_sec:
                segments.append((round(start,3), round(end,3)))
            start = None
    if start is not None:
        end = len(y) / sr
        if end - start >= min_speech_sec:
            segments.append((round(start,3), round(end,3)))
    return segments

# basic webrtcvad pipeline
def vad_detect(wav_path, sr=16000, aggressiveness=2, frame_ms=30, padding_ms=300):
    import webrtcvad
    import math
    import wave
    vb = webrtcvad.Vad(aggressiveness)
    data, sr_read = sf.read(wav_path, dtype='int16')
    if data.ndim > 1:
        data = data.mean(axis=1).astype('int16')
    raw = data.tobytes()
    bytes_per_sample = 2
    frame_length = int(sr * frame_ms / 1000.0) * bytes_per_sample
    frames = []
    offset = 0
    timestamp = 0.0
    duration = (frame_length/bytes_per_sample)/sr
    while offset + frame_length <= len(raw):
        frames.append((timestamp, raw[offset:offset+frame_length]))
        offset += frame_length
        timestamp += duration
    # collector (simple)
    segments = []
    triggered = False
    start = 0.0
    silent_count = 0
    for (ts, f) in frames:
        is_speech = vb.is_speech(f, sr)
        if is_speech and not triggered:
            triggered = True
            start = ts
            silent_count = 0
        elif not is_speech and triggered:
            silent_count += 1
            # if many silent frames in a row, close segment
            if silent_count * frame_ms >= padding_ms:
                segments.append((round(start,3), round(ts,3)))
                triggered = False
                silent_count = 0
    if triggered:
        segments.append((round(start,3), round(timestamp,3)))
    return segments

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input_wav", required=True)
    parser.add_argument("--out", default="./output/segments.json")
    parser.add_argument("--method", choices=["energy","vad"], default="energy")
    parser.add_argument("--energy_ratio", type=float, default=0.6)
    args = parser.parse_args()

    wav = Path(args.input_wav)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    if args.method == "vad" and HAVE_VAD:
        segs = vad_detect(str(wav))
    else:
        if args.method == "vad":
            print("webrtcvad not installed; falling back to energy.")
        segs = energy_detect(str(wav), energy_ratio=args.energy_ratio)

    seg_json = [{"start": float(s), "end": float(e)} for s,e in segs]
    with open(out, "w") as f:
        json.dump(seg_json, f, indent=2)
    print("Wrote segments:", out)
    print("Detected segments count:", len(seg_json))

if __name__ == "__main__":
    main()
