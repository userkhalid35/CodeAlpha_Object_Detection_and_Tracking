# ui/main_window.py
"""
Main application window with dockable panels, central video canvas,
toolbar and status bar.
"""
import os
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QDockWidget, QToolBar, QStatusBar, QFrame, QPushButton,
    QFileDialog, QMessageBox, QApplication, QScrollArea
)
from PySide6.QtCore import Qt, QSize, Signal, Slot
from PySide6.QtGui import QAction, QIcon, QPixmap, QKeySequence

from ui.widgets import ThresholdSlider, TelemetryPanel, ControlBar
from ui.theme import DARK_THEME, LIGHT_THEME


class MainWindow(QMainWindow):
    # Signals forwarded to controller
    source_selected = Signal(str, bool)  # path, is_webcam
    stop_requested = Signal()
    pause_toggled = Signal(bool)         # True -> pause, False -> resume
    record_toggled = Signal()
    screenshot_requested = Signal()
    confidence_changed = Signal(float)
    iou_changed = Signal(float)
    theme_changed = Signal(str)          # "dark" or "light"
    export_requested = Signal()
    exit_app = Signal()

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Object Detection & Tracking Suite")
        self.setMinimumSize(1200, 800)
        self.current_theme = "dark"

        self._setup_ui()
        self._apply_theme(self.current_theme)

    def _setup_ui(self):
        # Central video display
        self.video_label = QLabel("No video feed")
        self.video_label.setAlignment(Qt.AlignCenter)
        self.video_label.setStyleSheet("background-color: #000000; color: #888888;")
        self.video_label.setMinimumSize(640, 480)
        self.video_label.setScaledContents(True)
        central_frame = QFrame()
        central_frame.setObjectName("centralFrame")
        layout = QVBoxLayout(central_frame)
        layout.addWidget(self.video_label)
        self.setCentralWidget(central_frame)

        # Toolbar
        self.toolbar = QToolBar("Main Toolbar")
        self.toolbar.setMovable(False)
        self.addToolBar(Qt.TopToolBarArea, self.toolbar)

        self.action_open_video = QAction("Open Video", self)
        self.action_open_video.triggered.connect(self._on_open_video)
        self.action_webcam = QAction("Webcam", self)
        self.action_webcam.triggered.connect(self._on_start_webcam)
        self.action_stop = QAction("Stop", self)
        self.action_stop.triggered.connect(self.stop_requested.emit)
        self.action_export = QAction("Export CSV", self)
        self.action_export.triggered.connect(self.export_requested.emit)
        self.action_theme = QAction("Toggle Theme", self)
        self.action_theme.triggered.connect(self._toggle_theme)

        self.toolbar.addAction(self.action_open_video)
        self.toolbar.addAction(self.action_webcam)
        self.toolbar.addSeparator()
        self.toolbar.addAction(self.action_stop)
        self.toolbar.addSeparator()
        self.toolbar.addAction(self.action_export)
        self.toolbar.addAction(self.action_theme)

        # Dock widget for side panel
        self.dock = QDockWidget("Controls", self)
        self.dock.setFeatures(QDockWidget.DockWidgetMovable |
                              QDockWidget.DockWidgetFloatable)
        self.dock.setAllowedAreas(Qt.LeftDockWidgetArea | Qt.RightDockWidgetArea)
        self.addDockWidget(Qt.LeftDockWidgetArea, self.dock)

        dock_content = QWidget()
        dock_layout = QVBoxLayout(dock_content)
        dock_layout.setContentsMargins(8, 8, 8, 8)
        dock_layout.setSpacing(8)

        # Threshold sliders
        self.conf_slider = ThresholdSlider("Confidence", 0.0, 1.0, 0.25)
        self.iou_slider = ThresholdSlider("IOU", 0.0, 1.0, 0.45)
        self.conf_slider.valueChanged.connect(self.confidence_changed.emit)
        self.iou_slider.valueChanged.connect(self.iou_changed.emit)

        # Control buttons
        self.control_bar = ControlBar()
        self.control_bar.play_pause_clicked.connect(self._on_play_pause)
        self.control_bar.stop_clicked.connect(self.stop_requested.emit)
        self.control_bar.record_clicked.connect(self.record_toggled.emit)
        self.control_bar.screenshot_clicked.connect(self.screenshot_requested.emit)

        # Telemetry panel
        self.telemetry_panel = TelemetryPanel()

        dock_layout.addWidget(self.conf_slider)
        dock_layout.addWidget(self.iou_slider)
        dock_layout.addWidget(self.control_bar)
        dock_layout.addWidget(self.telemetry_panel)
        dock_layout.addStretch()
        self.dock.setWidget(dock_content)

        # Status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready")

        # Store actions for enabling/disabling
        self.video_actions = [
            self.action_open_video, self.action_webcam,
            self.control_bar.btn_record, self.control_bar.btn_screenshot
        ]

    def set_frame(self, pixmap: QPixmap):
        """Update central video display with a new frame."""
        # scaledContents=True on the label handles scaling automatically
        self.video_label.setPixmap(pixmap)

    def update_telemetry(self, fps: float, active: int,
                         frame_idx: int, elapsed: float):
        self.telemetry_panel.update_metrics(fps, active, frame_idx, elapsed)

    def set_status(self, message: str):
        self.status_bar.showMessage(message)

    def show_error(self, message: str):
        QMessageBox.critical(self, "Error", message)

    def show_info(self, message: str):
        QMessageBox.information(self, "Information", message)

    def set_playing_state(self, playing: bool):
        self.control_bar.set_playing_state(playing)

    def set_recording_state(self, recording: bool):
        self.control_bar.btn_record.setText("⏺ Recording" if recording else "⏺ Record")

    def _on_open_video(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select Video File", "",
            "Video Files (*.mp4 *.avi *.mov *.mkv);;All Files (*)"
        )
        if path:
            self.source_selected.emit(path, False)

    def _on_start_webcam(self):
        # Use default camera index 0
        self.source_selected.emit("0", True)

    def _on_play_pause(self, paused: bool):
        self.pause_toggled.emit(paused)

    def _toggle_theme(self):
        new_theme = "light" if self.current_theme == "dark" else "dark"
        self._apply_theme(new_theme)
        self.current_theme = new_theme
        self.theme_changed.emit(new_theme)

    def _apply_theme(self, theme_name: str):
        if theme_name == "dark":
            self.setStyleSheet(DARK_THEME)
        else:
            self.setStyleSheet(LIGHT_THEME)

    def closeEvent(self, event):
        self.exit_app.emit()
        event.accept()