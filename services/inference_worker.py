# services/inference_worker.py
"""
Threaded video processing worker: reads frames, runs YOLO+ByteTrack,
emits annotated frames and telemetry via Qt signals.
All heavy operations stay inside the worker thread.
"""
import time
import cv2
from datetime import datetime

from typing import Optional, List

import numpy as np

from PySide6.QtCore import QThread, Signal, QMutex, QMutexLocker
from PySide6.QtGui import QImage, QPixmap

from tracker.bytetrack_impl import ByteTrackWrapper
from models.detection_model import TrackedObject, TelemetryMetrics, DetectionLogEntry


class InferenceWorker(QThread):
    # Signals to main thread (all thread‑safe)
    frame_ready = Signal(QPixmap)
    telemetry_updated = Signal(TelemetryMetrics)
    log_entry_ready = Signal(DetectionLogEntry)
    status_message = Signal(str)
    error_occurred = Signal(str)
    recording_state_changed = Signal(bool)
    finished = Signal()  # re‑emit for clarity

    @property
    def is_recording(self) -> bool:
        # Best-effort visibility; exact state is controlled inside the worker thread.
        return self._recording

    def __init__(self, parent=None):
        super().__init__(parent)
        self._mutex = QMutex()
        self._stop_requested = False
        self._paused = False

        # Sources & I/O
        self.video_source = None          # str path or int for webcam
        self._is_webcam = False
        self._cap: Optional[cv2.VideoCapture] = None

        # Model & Tracker
        self.model_path = "yolov8n.pt"
        self.conf_threshold = 0.25
        self.iou_threshold = 0.45
        self._tracker: Optional[ByteTrackWrapper] = None

        # Recording – thread‑safe request flags
        self._record_request_path: Optional[str] = None
        self._stop_record_request = False
        self._record_writer: Optional[cv2.VideoWriter] = None
        self._recording = False
        self._record_fps = 30.0
        self._frame_width = 640
        self._frame_height = 480

        # Telemetry accumulators
        self._frame_index = 0
        self._start_time = 0.0
        self._fps = 0.0
        self._fps_frame_count = 0
        self._fps_last_time = time.time()

    def setup_source(self, source, is_webcam: bool = False):
        """Configure video source before starting thread."""
        self.video_source = source
        self._is_webcam = is_webcam

    def set_thresholds(self, conf: float, iou: float):
        if self._tracker:
            self._tracker.update_thresholds(conf, iou)
        self.conf_threshold = conf
        self.iou_threshold = iou

    def start_recording(self, output_path: str):
        """Request the worker to start recording to the given path."""
        with QMutexLocker(self._mutex):
            self._record_request_path = output_path
            self._stop_record_request = False

    def stop_recording(self):
        """Request the worker to stop recording."""
        with QMutexLocker(self._mutex):
            self._stop_record_request = True

    def pause(self):
        with QMutexLocker(self._mutex):
            self._paused = True

    def resume(self):
        with QMutexLocker(self._mutex):
            self._paused = False

    def stop(self):
        """Request thread termination."""
        with QMutexLocker(self._mutex):
            self._stop_requested = True
            # Ensure we don't get stuck in a paused wait-loop.
            self._paused = False
        if self.isRunning():
            self.wait(5000)


    def _internal_start_recording(self):
        """Create VideoWriter using current frame dimensions (called from run loop)."""
        if self._record_writer is not None:
            self._record_writer.release()
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        self._record_writer = cv2.VideoWriter(
            self._record_request_path, fourcc,
            self._record_fps, (self._frame_width, self._frame_height)
        )
        if self._record_writer.isOpened():
            self._recording = True
            self.recording_state_changed.emit(True)
            self.status_message.emit(f"Recording started: {self._record_request_path}")
        else:
            self.error_occurred.emit("Failed to open video writer for recording.")
            self._record_writer = None
        self._record_request_path = None

    def _internal_stop_recording(self):
        if self._record_writer:
            self._record_writer.release()
            self._record_writer = None
        self._recording = False
        self.recording_state_changed.emit(False)
        self.status_message.emit("Recording stopped")
        self._stop_record_request = False

    def run(self):
        """Main processing loop."""
        self._stop_requested = False
        self._paused = False

        try:
            # Initialize model
            self.status_message.emit(f"Loading model {self.model_path} ...")
            try:
                self._tracker = ByteTrackWrapper(
                    self.model_path,
                    confidence=self.conf_threshold,
                    iou=self.iou_threshold
                )
            except Exception as e:
                # If model path is missing, do not crash GUI thread.
                self.error_occurred.emit(
                    "Model failed to load. "
                    "Check 'default_weights' in config/settings.json or download the model. "
                    f"Details: {e}"
                )
                return
            self.status_message.emit("Model loaded successfully.")

            # Open video capture
            try:
                if self._is_webcam:
                    idx = int(self.video_source) if str(self.video_source).isdigit() else 0
                    cap = cv2.VideoCapture(idx, cv2.CAP_DSHOW)
                    if not cap.isOpened():
                        cap.release()
                        cap = cv2.VideoCapture(idx)
                    self._cap = cap
                else:
                    self._cap = cv2.VideoCapture(str(self.video_source))
            except Exception as e:
                self.error_occurred.emit(f"Failed to open source: {self.video_source} ({e})")
                return

            if not self._cap.isOpened():
                self.error_occurred.emit(f"Cannot open source: {self.video_source}")
                return


            # Store actual frame dimensions
            self._frame_width = int(self._cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            self._frame_height = int(self._cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            fps = self._cap.get(cv2.CAP_PROP_FPS)
            if fps <= 0:
                fps = 30.0
            self._record_fps = fps

            self._frame_index = 0
            self._start_time = time.time()
            self._fps_frame_count = 0
            self._fps_last_time = time.time()

            while not self._stop_requested:
                # Handle pause
                # Keep stop responsive while paused.
                with QMutexLocker(self._mutex):
                    paused_now = self._paused
                if paused_now:
                    self.status_message.emit("Paused")
                    while True:
                        with QMutexLocker(self._mutex):
                            if self._stop_requested:
                                break
                            paused_now = self._paused
                        if not paused_now:
                            break
                        self.msleep(50)
                    if self._stop_requested:
                        break
                    self.status_message.emit("Resumed")

                ret, frame = self._cap.read()

                if not ret:
                    self.status_message.emit("End of stream or read error.")
                    break

                # Process frame
                processed_frame, tracks = self._tracker.update(frame)

                # Recording logic (thread‑safe flags)
                with QMutexLocker(self._mutex):
                    if self._record_request_path is not None and not self._recording:
                        self._internal_start_recording()
                    if self._stop_record_request and self._recording:
                        self._internal_stop_recording()

                    writer = self._record_writer
                    is_rec = self._recording

                # Write frame if recording (avoid accessing shared members outside the lock)
                if is_rec and writer is not None:
                    writer.write(processed_frame)

                # Update telemetry
                self._frame_index += 1
                elapsed = time.time() - self._start_time
                self._fps_frame_count += 1
                now = time.time()
                if (now - self._fps_last_time) >= 1.0:
                    self._fps = self._fps_frame_count / (now - self._fps_last_time)
                    self._fps_frame_count = 0
                    self._fps_last_time = now

                telemetry = TelemetryMetrics(
                    fps=round(self._fps, 2),
                    frame_index=self._frame_index,
                    elapsed_seconds=round(elapsed, 2),
                    active_tracks=tracks
                )

                # Convert frame to QPixmap for GUI
                rgb_frame = cv2.cvtColor(processed_frame, cv2.COLOR_BGR2RGB)
                h, w, ch = rgb_frame.shape
                bytes_per_line = ch * w
                qt_img = QImage(rgb_frame.data, w, h, bytes_per_line, QImage.Format_RGB888)
                pixmap = QPixmap.fromImage(qt_img.copy())

                # Emit signals
                self.frame_ready.emit(pixmap)
                self.telemetry_updated.emit(telemetry)

                # Emit log entry for each tracked object
                for obj in tracks:
                    log = DetectionLogEntry(
                        timestamp=datetime.now(),
                        frame_index=self._frame_index,
                        track_id=obj.track_id,
                        class_name=obj.class_name,
                        confidence=obj.confidence,
                        bbox_x1=obj.bbox[0],
                        bbox_y1=obj.bbox[1],
                        bbox_x2=obj.bbox[2],
                        bbox_y2=obj.bbox[3]
                    )
                    self.log_entry_ready.emit(log)

                # Small sleep to avoid hogging CPU
                self.msleep(1)

            self.status_message.emit("Processing finished.")
        except Exception as e:
            self.error_occurred.emit(f"Worker exception: {str(e)}")
        finally:
            # Ensure recording is stopped and capture released
            try:
                if self._recording:
                    self._internal_stop_recording()
                elif self._record_writer is not None:
                    self._record_writer.release()
                    self._record_writer = None
            except Exception:
                pass
            try:
                if self._cap is not None:
                    self._cap.release()
                    self._cap = None
            except Exception:
                pass
            self.finished.emit()