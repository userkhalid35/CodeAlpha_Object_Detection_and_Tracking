# models/detection_model.py
"""
Data structures for detection, tracking state and telemetry.
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional, Tuple
import numpy as np


@dataclass
class TrackedObject:
    """Single tracked object information."""
    track_id: int
    class_id: int
    class_name: str
    confidence: float
    bbox: Tuple[int, int, int, int]  # x1, y1, x2, y2


@dataclass
class TelemetryMetrics:
    """Real‑time processing metrics."""
    fps: float = 0.0
    frame_index: int = 0
    elapsed_seconds: float = 0.0
    active_tracks: List[TrackedObject] = field(default_factory=list)

    @property
    def active_count(self) -> int:
        return len(self.active_tracks)


@dataclass
class DetectionLogEntry:
    """A single log line for CSV export."""
    timestamp: datetime
    frame_index: int
    track_id: int
    class_name: str
    confidence: float
    bbox_x1: int
    bbox_y1: int
    bbox_x2: int
    bbox_y2: int


@dataclass
class AppState:
    """Snapshot of current application configuration."""
    video_source: Optional[str] = None
    is_webcam: bool = False
    is_playing: bool = False
    is_paused: bool = False
    is_recording: bool = False
    confidence_threshold: float = 0.25
    iou_threshold: float = 0.45
    model_path: str = "yolo11n.pt"