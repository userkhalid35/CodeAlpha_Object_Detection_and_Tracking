# Object Detection & Multi-Object Tracking Suite

Enterprise‑grade desktop application for real‑time object detection and tracking using YOLOv11 and ByteTrack. Built with PySide6 (Qt6) and OpenCV, it offers a clean, IDE‑inspired interface with full video I/O, data export, and theme support.

## Features

- **Deep Learning Inference** – YOLOv11 with automatic weight download.
- **ByteTrack Integration** – Persistent, unique tracking IDs across frames.
- **Multi‑Source** – Seamlessly switch between video files and webcams.
- **Real‑Time Telemetry** – Live FPS, active tracks, frame index, elapsed time.
- **Recording & Screenshots** – Save processed streams and capture frames.
- **Theme Engine** – Dark and light modern QSS themes.
- **Data Export** – Export detection logs to CSV for further analysis.
- **Robust Error Handling** – Graceful fallbacks, thread‑safe design, no silent crashes.

## Installation

### Prerequisites
- Python 3.12 or later
- pip
- (Optional) Virtual environment recommended

### Setup

```bash
# Clone or download the project
cd object-tracking-suite

# Create virtual environment
python -m venv venv
source venv/bin/activate   # Linux/macOS
venv\Scripts\activate      # Windows

# Install dependencies
pip install -r requirements.txt