# tracker/bytetrack_impl.py
"""
Wrapper around Ultralytics YOLO model.track() for ByteTrack integration.
"""
import cv2
from typing import List, Optional, Tuple
import numpy as np
from ultralytics import YOLO
from models.detection_model import TrackedObject


class ByteTrackWrapper:
    """
    Encapsulates YOLO + ByteTrack inference.
    Supports any YOLO model and tracks objects frame by frame.
    """

    def __init__(self, model_path: str = "yolov8n.pt",
                 confidence: float = 0.25,
                 iou: float = 0.45) -> None:
        """
        Initialize model and set tracking parameters.
        The model will be downloaded automatically if missing.
        """
        self.model = YOLO(model_path)
        self.conf_thres = confidence
        self.iou_thres = iou
        # Use built‑in ByteTrack config.
        # Ultralytics resolves relative paths inconsistently depending on cwd.
        # Resolve the bundled yaml path from the ultralytics package.
        import ultralytics  # local import to avoid module-level dependency surprises
        from pathlib import Path
        import torch

        pkg_base = Path(ultralytics.__file__).resolve().parent
        cfg_path = pkg_base / "cfg" / "trackers" / "bytetrack.yaml"
        self.tracker_config = str(cfg_path) if cfg_path.is_file() else "bytetrack.yaml"

        # Hardware acceleration auto-detection
        self.device = 0 if torch.cuda.is_available() else "cpu"

    def update(self, frame: np.ndarray,
               persist: bool = True) -> Tuple[np.ndarray, List[TrackedObject]]:
        """
        Run detection + tracking on a BGR frame.
        Returns:
            annotated_frame: frame with boxes/labels drawn (BGR).
            tracked_objects: list of TrackedObject instances.
        """
        # Use a smaller input size for speed and deterministic, low-overhead inference.
        # Users can still tune confidence/IoU from the UI.
        results = self.model.track(
            source=frame,
            conf=self.conf_thres,
            iou=self.iou_thres,
            persist=persist,
            tracker=self.tracker_config,
            verbose=False,
            imgsz=416,
            device=self.device
        )

        annotated_frame = frame.copy()
        tracked_objects: List[TrackedObject] = []

        if results is None or len(results) == 0:
            return annotated_frame, tracked_objects

        # First result (single image)
        result = results[0]
        if result.boxes is None or result.boxes.id is None:
            return annotated_frame, tracked_objects

        boxes = result.boxes.xyxy.cpu().numpy()
        track_ids = result.boxes.id.cpu().numpy().astype(int)
        class_ids = result.boxes.cls.cpu().numpy().astype(int)
        confidences = result.boxes.conf.cpu().numpy()

        for i in range(len(boxes)):
            x1, y1, x2, y2 = map(int, boxes[i])
            obj = TrackedObject(
                track_id=int(track_ids[i]),
                class_id=class_ids[i],
                class_name=self.model.names[class_ids[i]],
                confidence=float(confidences[i]),
                bbox=(x1, y1, x2, y2)
            )
            tracked_objects.append(obj)

            # Draw bounding box and label on annotated frame
            color = (0, 255, 0)
            cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), color, 2)
            label = f"ID:{obj.track_id} {obj.class_name} {obj.confidence:.2f}"
            (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX,
                                          0.6, 2)
            cv2.rectangle(annotated_frame, (x1, y1 - th - 5),
                          (x1 + tw, y1), color, -1)
            cv2.putText(annotated_frame, label, (x1, y1 - 5),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)

        return annotated_frame, tracked_objects

    def update_thresholds(self, confidence: float, iou: float) -> None:
        """Dynamic threshold update during runtime."""
        self.conf_thres = confidence
        self.iou_thres = iou