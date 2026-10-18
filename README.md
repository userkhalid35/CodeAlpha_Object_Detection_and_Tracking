# Object Detection & Multi-Object Tracking Suite

Enterprise-grade desktop application for real-time object detection and multi-object tracking powered by **Ultralytics YOLOv8** and **ByteTrack**. Built with **PySide6 (Qt6)** and **OpenCV**, it offers a clean, IDE-inspired graphical interface with multi-source video input, live telemetry, dynamic threshold adjustment, recording, frame capture, CSV data export, and dark/light theme switching.

---

## Features

- **Deep Learning Inference** – Powered by YOLOv8 (`yolov8n.pt` bundled by default). Compatible with any Ultralytics YOLO weights (`yolov8s.pt`, `yolov8m.pt`, custom `.pt` checkpoints).
- **ByteTrack Tracking** – Persistent, deterministic object tracking IDs across consecutive frames with automatic CUDA acceleration detection and CPU fallback.
- **Multi-Source Video Input** – Seamlessly switch between video files (`.mp4`, `.avi`, `.mov`, `.mkv`) and live webcams via DirectShow (`CAP_DSHOW`) on Windows.
- **Real-Time Telemetry** – Live metrics dashboard displaying FPS, active tracks count, current frame index, and total elapsed runtime.
- **Interactive Control** – Dynamic, bidirectional confidence and IoU threshold sliders with signal-storm protection.
- **Recording & Frame Capture** – One-click MP4 recording and PNG frame screenshot capture with safe directory provisioning.
- **Telemetry & Detection Logs** – Export complete bounding-box tracking history to structured CSV files.
- **Theme Engine** – High-contrast Dark and Light modern QSS themes.
- **Zero-Crash Architecture** – Multi-threaded design using Qt worker threads (`QThread`), mutex guards, global exception trapping, and root-anchored logging (`app.log`).

---

## Quick Start (Windows - One Command)

### Prerequisites
- **Operating System**: Windows 10 or Windows 11 (64-bit)
- **Python**: Python **3.10, 3.11, or 3.12** installed from [python.org](https://www.python.org/downloads/) with **"Add python.exe to PATH"** checked
- **Git**: Installed from [git-scm.com](https://git-scm.com/) (optional if downloading as ZIP)

### Automated Launch
Clone the repository and run `run.bat`:

```cmd
git clone https://github.com/userkhalid35/CodeAlpha_Object_Detection_and_Tracking.git
cd CodeAlpha_Object_Detection_and_Tracking
run.bat
```

> **Note**: `run.bat` automatically:
> 1. Detects your Python 3.10–3.12 interpreter.
> 2. Provisions an isolated virtual environment (`.venv/`).
> 3. Installs compatible pre-built binary wheels once (subsequent launches start in < 1 second via stamp verification).
> 4. Verifies model weights and launches the PySide6 application.

---

## Manual Setup

If you prefer manual environment configuration or are developing on Linux / macOS:

### Windows (Command Prompt - CMD)
```cmd
cd CodeAlpha_Object_Detection_and_Tracking
py -3.12 -m venv .venv
.venv\Scripts\activate.bat
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```

### Windows (PowerShell)
```powershell
cd CodeAlpha_Object_Detection_and_Tracking
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```

### Linux / macOS
```bash
cd CodeAlpha_Object_Detection_and_Tracking
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```

---

## Model Configuration & Weights

- **Default Model**: The suite ships configured for `yolov8n.pt` (included in the root repository).
- **Custom Weights**: You can drop any custom YOLO `.pt` model weights into the project root and reference them in `config/settings.json` or load them dynamically.
- **Automatic Fallback**: If a specified weight file is not found locally, Ultralytics will automatically download the official weights on first stream start.

---

## Troubleshooting

### 1. `[ERROR] No compatible Python 3.10, 3.11, or 3.12 installation was detected`
- Download Python 3.12 from [python.org](https://www.python.org/downloads/).
- During installation, **ensure you check the box: "Add python.exe to PATH"**.
- If Python is installed via Microsoft Store, install standard CPython from python.org instead.

### 2. First Run Takes 2–5 Minutes
- The first launch downloads PyTorch (~150 MB) and PySide6 wheels. Subsequent launches check the `.installed.stamp` cache and launch in under 1 second.

### 3. Webcam Fails to Open or Screen is Black
- Ensure no other application (Zoom, Teams, Camera app, browser) is using your webcam.
- On Windows, the application uses OpenCV's DirectShow backend (`cv2.CAP_DSHOW`) with standard fallback. Check Windows Privacy settings: **Settings > Privacy & Security > Camera > Allow desktop apps to access your camera**.

### 4. C++ Build Tool Errors During Pip Install
- The repository uses strictly pinned pre-built binary wheels (`torch==2.3.1`, `torchvision==0.18.1`, `numpy==1.26.4`, `lapx>=0.5.2`) targeting Python 3.10–3.12, completely avoiding MSVC C++ build tool requirements. Ensure you are not running Python 3.13 or 3.15.

---

## License

This project is licensed under the MIT License.