# ui/widgets.py
"""
Composite UI components: sliders, telemetry panel, control bar.
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QSlider,
    QDoubleSpinBox, QGroupBox, QTableWidget, QTableWidgetItem,
    QHeaderView, QPushButton, QFrame, QSizePolicy, QScrollArea
)
from PySide6.QtCore import Qt, Signal


class ThresholdSlider(QWidget):
    """A combined slider + spinbox for floating point threshold adjustment."""
    valueChanged = Signal(float)

    def __init__(self, title: str, min_val: float = 0.0,
                 max_val: float = 1.0, default: float = 0.25,
                 decimals: int = 2, parent=None):
        super().__init__(parent)
        self.decimals = decimals
        self.scale = 10 ** decimals
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.label = QLabel(title)
        self.label.setFixedWidth(100)
        self.slider = QSlider(Qt.Horizontal)
        self.slider.setRange(int(min_val * self.scale),
                             int(max_val * self.scale))
        self.slider.setValue(int(default * self.scale))
        self.slider.valueChanged.connect(self._on_slider_changed)

        self.spin = QDoubleSpinBox()
        self.spin.setRange(min_val, max_val)
        self.spin.setSingleStep(0.05)
        self.spin.setDecimals(decimals)
        self.spin.setValue(default)
        self.spin.valueChanged.connect(self._on_spin_changed)

        layout.addWidget(self.label)
        layout.addWidget(self.slider)
        layout.addWidget(self.spin)

    def _on_slider_changed(self, val: int):
        real = val / self.scale
        self.spin.blockSignals(True)
        self.spin.setValue(real)
        self.spin.blockSignals(False)
        self.valueChanged.emit(real)

    def _on_spin_changed(self, val: float):
        slider_val = int(round(val * self.scale))
        self.slider.blockSignals(True)
        self.slider.setValue(slider_val)
        self.slider.blockSignals(False)
        self.valueChanged.emit(val)

    def setValue(self, val: float, block_signals: bool = False):
        """
        Synchronize spinbox and slider programmatically.
        Blocks child signals during update to prevent signal storm.
        Emits valueChanged at most once unless block_signals is True.
        """
        slider_val = int(round(val * self.scale))
        self.spin.blockSignals(True)
        self.slider.blockSignals(True)
        self.spin.setValue(val)
        self.slider.setValue(slider_val)
        self.spin.blockSignals(False)
        self.slider.blockSignals(False)
        if not block_signals:
            self.valueChanged.emit(val)

    def value(self) -> float:
        return self.spin.value()


class TelemetryPanel(QGroupBox):
    """Real‑time metrics table showing FPS, tracks, frame index, etc."""

    def __init__(self, parent=None):
        super().__init__("Live Telemetry", parent)
        layout = QVBoxLayout(self)

        self.table = QTableWidget(0, 2)
        self.table.setHorizontalHeaderLabels(["Metric", "Value"])
        self.table.horizontalHeader().setSectionResizeMode(
            0, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(
            1, QHeaderView.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionMode(QTableWidget.NoSelection)
        self.table.setMaximumHeight(180)
        layout.addWidget(self.table)

        # Predefined rows
        self.metrics = {
            "FPS": "0.0",
            "Active Tracks": "0",
            "Frame Index": "0",
            "Elapsed Time (s)": "0.0"
        }
        self._populate()

    def _populate(self):
        self.table.setRowCount(len(self.metrics))
        for row, (name, val) in enumerate(self.metrics.items()):
            self.table.setItem(row, 0, QTableWidgetItem(name))
            self.table.setItem(row, 1, QTableWidgetItem(val))

    def update_metrics(self, fps: float, active: int, frame_idx: int,
                       elapsed: float):
        self.metrics["FPS"] = f"{fps:.1f}"
        self.metrics["Active Tracks"] = str(active)
        self.metrics["Frame Index"] = str(frame_idx)
        self.metrics["Elapsed Time (s)"] = f"{elapsed:.1f}"
        for row, key in enumerate(self.metrics):
            self.table.item(row, 1).setText(self.metrics[key])


class ControlBar(QWidget):
    """Row of action buttons for video control."""
    play_pause_clicked = Signal(bool)   # True = pause, False = play
    stop_clicked = Signal()
    record_clicked = Signal()
    screenshot_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.btn_play_pause = QPushButton("⏸ Pause")
        self.btn_stop = QPushButton("⏹ Stop")
        self.btn_record = QPushButton("⏺ Record")
        self.btn_screenshot = QPushButton("📷 Screenshot")

        self.btn_play_pause.setCheckable(True)
        self.btn_play_pause.clicked.connect(
            lambda checked: self.play_pause_clicked.emit(checked))
        self.btn_stop.clicked.connect(self.stop_clicked.emit)
        self.btn_record.clicked.connect(self.record_clicked.emit)
        self.btn_screenshot.clicked.connect(self.screenshot_clicked.emit)

        layout.addWidget(self.btn_play_pause)
        layout.addWidget(self.btn_stop)
        layout.addWidget(self.btn_record)
        layout.addWidget(self.btn_screenshot)
        layout.addStretch()

    def set_playing_state(self, playing: bool):
        self.btn_play_pause.setText("⏸ Pause" if playing else "▶ Play")
        self.btn_play_pause.setChecked(playing)