# controllers/main_controller.py
"""
Application orchestrator: connects UI signals to model/worker,
manages settings persistence, file exports, and overall state.
"""
import os
import json
import logging
from pathlib import Path
from typing import List, Optional

from PySide6.QtCore import QObject, Slot
from PySide6.QtWidgets import QApplication, QFileDialog

from ui.main_window import MainWindow
from services.inference_worker import InferenceWorker
from models.detection_model import (
    DetectionLogEntry, AppState, TelemetryMetrics
)
from utils.helpers import export_detection_logs, capture_screenshot, create_output_dir

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SETTINGS_FILE = PROJECT_ROOT / "config" / "settings.json"
SCREENSHOTS_DIR = PROJECT_ROOT / "screenshots"
OUTPUT_DIR = PROJECT_ROOT / "output"


class MainController(QObject):
    def __init__(self, app: QApplication):
        super().__init__()
        self.app = app
        self.window = MainWindow()
        self.worker: Optional[InferenceWorker] = None
        self.state = AppState()
        # Cap the in-memory log cache to avoid unbounded growth.
        # Export uses this cache.
        self.log_cache: List[DetectionLogEntry] = []
        self.max_log_entries: int = 50_000

        # Settings
        self.settings = self._load_settings()

        # Apply initial settings
        self.window.setGeometry(
            self.settings.get("window_geometry", {}).get("x", 100),
            self.settings.get("window_geometry", {}).get("y", 100),
            self.settings.get("window_geometry", {}).get("width", 1400),
            self.settings.get("window_geometry", {}).get("height", 900)
        )
        theme = self.settings.get("theme", "dark")
        self.window._apply_theme(theme)
        self.window.current_theme = theme

        # Initialize sliders cleanly without signal storm
        conf_val = float(self.settings.get("model", {}).get("confidence_threshold", 0.25))
        iou_val = float(self.settings.get("model", {}).get("iou_threshold", 0.45))
        self.window.conf_slider.setValue(conf_val, block_signals=True)
        self.window.iou_slider.setValue(iou_val, block_signals=True)

        raw_weights = self.settings.get("model", {}).get("default_weights", "yolov8n.pt")
        weight_path = PROJECT_ROOT / raw_weights
        self.state.model_path = str(weight_path) if weight_path.is_file() else raw_weights

        # Connect signals
        self._connect_signals()

        self.window.show()

    def _connect_signals(self):
        win = self.window
        win.source_selected.connect(self._on_source_selected)
        win.stop_requested.connect(self._on_stop)
        win.pause_toggled.connect(self._on_pause_toggle)
        win.record_toggled.connect(self._on_record_toggle)
        win.screenshot_requested.connect(self._on_screenshot)
        win.confidence_changed.connect(self._on_confidence_changed)
        win.iou_changed.connect(self._on_iou_changed)
        win.theme_changed.connect(self._on_theme_changed)
        win.export_requested.connect(self._on_export)
        win.exit_app.connect(self._on_exit)

    def _load_settings(self) -> dict:
        try:
            if SETTINGS_FILE.is_file():
                with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            return {}
        except Exception as e:
            logger.error(f"Failed to load settings, using defaults: {e}")
            return {}

    def _save_settings(self):
        model_weight_str = self.state.model_path
        try:
            p = Path(model_weight_str)
            if p.is_relative_to(PROJECT_ROOT):
                model_weight_str = str(p.relative_to(PROJECT_ROOT))
        except (ValueError, TypeError):
            pass

        data = {
            "theme": self.window.current_theme,
            "window_geometry": {
                "x": self.window.geometry().x(),
                "y": self.window.geometry().y(),
                "width": self.window.geometry().width(),
                "height": self.window.geometry().height()
            },
            "model": {
                "confidence_threshold": self.window.conf_slider.value(),
                "iou_threshold": self.window.iou_slider.value(),
                "default_weights": model_weight_str
            }
        }
        try:
            SETTINGS_FILE.parent.mkdir(parents=True, exist_ok=True)
            with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Could not save settings: {e}")

    def _cleanup_worker(self):
        """Disconnect all signals from the old worker to avoid duplicates."""
        if self.worker is None:
            return
        try:
            self.worker.frame_ready.disconnect()
            self.worker.telemetry_updated.disconnect()
            self.worker.log_entry_ready.disconnect()
            self.worker.status_message.disconnect()
            self.worker.error_occurred.disconnect()
            self.worker.recording_state_changed.disconnect()
            self.worker.finished.disconnect()
        except RuntimeError:
            # Already disconnected or never connected
            pass

    def _start_worker(self, source, is_webcam: bool):
        # Stop and clean up existing worker
        if self.worker and self.worker.isRunning():
            self.worker.stop()
            self.worker.wait(3000)
        self._cleanup_worker()

        self.log_cache.clear()
        self.worker = InferenceWorker()
        self.worker.setup_source(source, is_webcam)
        self.worker.model_path = self.state.model_path
        self.worker.set_thresholds(
            self.window.conf_slider.value(),
            self.window.iou_slider.value()
        )

        # Worker signals
        self.worker.frame_ready.connect(self.window.set_frame)
        self.worker.telemetry_updated.connect(self._on_telemetry)
        self.worker.log_entry_ready.connect(self._on_log_entry)
        self.worker.status_message.connect(self.window.set_status)
        self.worker.error_occurred.connect(self._on_worker_error)
        self.worker.recording_state_changed.connect(
            self.window.set_recording_state)
        self.worker.finished.connect(self._on_worker_finished)

        self.worker.start()
        self.window.set_playing_state(True)
        self.window.set_status(f"Processing: {source}")

    @Slot(str, bool)
    def _on_source_selected(self, source: str, is_webcam: bool):
        self.state.video_source = source
        self.state.is_webcam = is_webcam
        self._start_worker(source, is_webcam)

    @Slot()
    def _on_stop(self):
        if self.worker:
            self.worker.stop()
        self.window.set_playing_state(False)

    @Slot(bool)
    def _on_pause_toggle(self, paused: bool):
        if self.worker:
            if paused:
                self.worker.pause()
            else:
                self.worker.resume()
            self.window.set_status("Paused" if paused else "Resumed")

    @Slot()
    def _on_record_toggle(self):
        if not self.worker or not self.worker.isRunning():
            self.window.show_error("No active stream to record.")
            return
        if self.worker.is_recording:
            self.worker.stop_recording()
        else:

            out_dir = create_output_dir(str(OUTPUT_DIR))
            default_path = os.path.join(out_dir, "recording.mp4")
            path, _ = QFileDialog.getSaveFileName(
                self.window, "Save Recording", default_path,
                "Video Files (*.mp4 *.avi)"
            )
            if path:
                self.worker.start_recording(path)
            else:
                self.window.set_status("Recording cancelled.")

    @Slot()
    def _on_screenshot(self):
        if not self.worker or not self.worker.isRunning():
            self.window.show_error("No video feed for screenshot.")
            return
        pixmap = self.window.video_label.pixmap()
        if pixmap and not pixmap.isNull():
            ss_dir = create_output_dir(str(SCREENSHOTS_DIR))
            path = capture_screenshot(pixmap, ss_dir)
            self.window.set_status(f"Screenshot saved: {path}")
        else:
            self.window.show_error("No frame available for screenshot.")

    @Slot(float)
    def _on_confidence_changed(self, val: float):
        if self.worker:
            self.worker.set_thresholds(val, self.window.iou_slider.value())

    @Slot(float)
    def _on_iou_changed(self, val: float):
        if self.worker:
            self.worker.set_thresholds(self.window.conf_slider.value(), val)

    @Slot(str)
    def _on_theme_changed(self, theme: str):
        self._save_settings()

    @Slot(TelemetryMetrics)
    def _on_telemetry(self, telemetry: TelemetryMetrics):
        self.window.update_telemetry(
            telemetry.fps, telemetry.active_count,
            telemetry.frame_index, telemetry.elapsed_seconds
        )

    @Slot(DetectionLogEntry)
    def _on_log_entry(self, entry: DetectionLogEntry):
        self.log_cache.append(entry)
        if len(self.log_cache) > self.max_log_entries:
            # Drop oldest entries to keep export bounded.
            overflow = len(self.log_cache) - self.max_log_entries
            if overflow > 0:
                del self.log_cache[:overflow]


    @Slot(str)
    def _on_worker_error(self, message: str):
        self.window.show_error(message)
        self.window.set_playing_state(False)

    @Slot()
    def _on_worker_finished(self):
        self.window.set_playing_state(False)
        self.window.set_status("Stream finished.")

    @Slot()
    def _on_export(self):
        if not self.log_cache:
            self.window.show_info("No tracking data to export.")
            return
        path, _ = QFileDialog.getSaveFileName(
            self.window, "Export Detection Log", "detections.csv",
            "CSV Files (*.csv)"
        )
        if path:
            try:
                export_detection_logs(self.log_cache, path)
                self.window.set_status(
                    f"Exported {len(self.log_cache)} entries to {path}")
            except Exception as e:
                self.window.show_error(f"Export failed: {str(e)}")

    @Slot()
    def _on_exit(self):
        self._save_settings()
        if self.worker and self.worker.isRunning():
            self.worker.stop()
            self.worker.wait(3000)
        self.app.quit()