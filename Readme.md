# 🎧 Audio Segmentation Pipeline – Internship Assignment

This project implements a **3-step automated pipeline** to extract, detect, and segment speech from a video/audio file.  
It includes an optional PowerShell script that **records the full execution** for demonstration purposes.

---

## 📁 Folder Structure
code/
│
├── 1_extract_audio.py # Step 1 – Extract audio from video (16kHz mono WAV)
├── 2_detect_speech_timestamps.py # Step 2 – Detect speech timestamps (energy/VAD)
├── 3_segment_audio.py # Step 3 – Cut audio into speech clips
│
├── run_and_record.ps1 # Automates the 3-step pipeline and records execution
├── run_log.txt # Console output log (auto-generated)
├── recording.mp4 # Screen recording of the pipeline run (auto-generated)
│
├── output/
│ ├── extracted_audio.wav # Extracted mono audio (16kHz)
│ ├── segments.json # Detected speech segments with start/end times
│ └── segments/
│ ├── segment_01.wav # Individual speech clip files
│ └── segment_33.wav
│
├── ssvid.net--Gachiakuta...mp4 # Sample input file
│
├── about-me.md # Personal details (for submission)
└── assignment-instructions.md # Provided assignment document


---

## 🧠 Overview

### Goal
To demonstrate end-to-end **speech activity detection and segmentation** from raw multimedia input.

### Key Capabilities
- Works with both `.mp4` and `.wav` inputs.
- Automatically extracts clean audio at 16kHz mono.
- Detects speech segments using:
  - **Energy-based VAD (default)** — simple & robust.
  - **WebRTC VAD** (optional, requires `webrtcvad` package).
- Exports:
  - `segments.json` → start & end timestamps.
  - Separate `.wav` clips for each speech segment.
- Optional: auto-records the run using PowerShell and `ffmpeg`.

---

## 🛠️ Setup Instructions

### 1. Clone or copy this repository
```bash
git clone https://github.com/<your-username>/<your-repo-name>.git
cd <your-repo-name>/code

2. Create a virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1    # (Windows PowerShell)

3. Install dependencies
python -m pip install --upgrade pip setuptools wheel
python -m pip install numpy soundfile pydub librosa tqdm moviepy imageio-ffmpeg
⚙️ No need to install system ffmpeg — imageio-ffmpeg bundles one automatically.


▶️ Running the Pipeline
Option A – Run all steps automatically (recommended)
    .\run_and_record.ps1
This will:
Extract audio from the input file.
Detect speech timestamps.
Cut and export speech clips.

Save:
Output files inside output/
Run log in run_log.txt
Screen recording in recording.mp4

Option B – Run manually (step-by-step)
Step 1 – Extract audio
    python 1_extract_audio.py --input "ssvid.net--Gachiakuta...mp4" --outdir ./output

Step 2 – Detect speech
    python 2_detect_speech_timestamps.py --input_wav ./output/extracted_audio.wav --out ./output/segments.json --method energy --energy_ratio 0.6

Step 3 – Segment audio
    python 3_segment_audio.py --input_wav ./output/extracted_audio.wav --segments_json ./output/segments.json --outdir ./output

📊 Example Output
segments.json
    [
  {"start": 0.52, "end": 3.12},
  {"start": 4.45, "end": 7.32},
  ...
]

Output Folder
    output/
├── extracted_audio.wav
├── segments.json
└── segments/
    ├── segment_01.wav
    ├── segment_02.wav
    └── ...

📄 Submission Checklist

 1_extract_audio.py, 2_detect_speech_timestamps.py, 3_segment_audio.py
 run_and_record.ps1
 output/ folder with generated files
 recording.mp4 (execution demo)
 run_log.txt
 about-me.md & assignment-instructions.md
 This README.md

👨‍💻 Author

Shikhar Maheshwari
Internship Assignment – Audio Processing Pipeline
📧 [shikharmaheshwari0403@gmail.com]
🕓 October 2025