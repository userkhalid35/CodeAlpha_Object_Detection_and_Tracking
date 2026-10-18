# utils/helpers.py
"""
I/O utilities: CSV export, screenshot capture, video writer setup.
"""
import os
import csv
from datetime import datetime
from pathlib import Path
from typing import List

import cv2
from PySide6.QtGui import QPixmap

from models.detection_model import DetectionLogEntry


def create_output_dir(base: str) -> str:
    """Ensure output directory exists and return its absolute path."""
    path = Path(base).resolve()
    path.mkdir(parents=True, exist_ok=True)
    return str(path)


def export_detection_logs(logs: List[DetectionLogEntry], filepath: str) -> None:
    """
    Writes all DetectionLogEntry items to a CSV file using standard csv module.
    """
    Path(filepath).resolve().parent.mkdir(parents=True, exist_ok=True)
    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([
            "timestamp", "frame_index", "track_id",
            "class_name", "confidence",
            "bbox_x1", "bbox_y1", "bbox_x2", "bbox_y2"
        ])
        for entry in logs:
            writer.writerow([
                entry.timestamp.isoformat(),
                entry.frame_index,
                entry.track_id,
                entry.class_name,
                f"{entry.confidence:.4f}",
                entry.bbox_x1, entry.bbox_y1,
                entry.bbox_x2, entry.bbox_y2
            ])


def capture_screenshot(pixmap: QPixmap, save_dir: str) -> str:
    """
    Save a QPixmap as PNG with timestamped filename.
    Returns the full path. Raises IOError if saving fails.
    """
    save_path = Path(save_dir).resolve()
    save_path.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    filename = f"screenshot_{timestamp}.png"
    filepath = str(save_path / filename)
    success = pixmap.save(filepath, "PNG")
    if not success:
        raise IOError(f"Failed to save screenshot to '{filepath}'. Check disk space or permissions.")
    return filepath


def create_video_writer(output_path: str, fps: float,
                        frame_width: int, frame_height: int) -> cv2.VideoWriter:
    """
    Create an OpenCV VideoWriter with mp4v codec.
    (Utility function – the worker uses its own logic internally.)
    """
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    return cv2.VideoWriter(output_path, fourcc, fps,
                           (frame_width, frame_height))