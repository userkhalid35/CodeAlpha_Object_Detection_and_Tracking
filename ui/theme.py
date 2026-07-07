# ui/theme.py
"""
Premium QSS style sheets for Dark and Light themes.
Inspired by modern IDEs with high contrast and clean typography.
"""

DARK_THEME = """
/* Global */
QWidget {
    background-color: #1e1e1e;
    color: #d4d4d4;
    font-family: "Segoe UI", "Roboto", sans-serif;
    font-size: 13px;
    selection-background-color: #264f78;
    selection-color: #ffffff;
}

/* Main window and central widget */
QMainWindow, QDialog, QFrame#centralFrame {
    background-color: #1e1e1e;
    border: none;
}

/* Menu bar */
QMenuBar {
    background-color: #2d2d30;
    color: #cccccc;
    border-bottom: 1px solid #3e3e42;
    padding: 2px;
}
QMenuBar::item {
    padding: 4px 12px;
    background: transparent;
}
QMenuBar::item:selected {
    background: #3e3e42;
}

/* Menus */
QMenu {
    background-color: #2d2d30;
    color: #cccccc;
    border: 1px solid #3e3e42;
    padding: 4px 0;
}
QMenu::item {
    padding: 6px 30px 6px 20px;
}
QMenu::item:selected {
    background-color: #094771;
}

/* Toolbar */
QToolBar {
    background-color: #252526;
    border-bottom: 1px solid #3e3e42;
    padding: 4px;
    spacing: 6px;
}
QToolButton {
    background-color: transparent;
    border: 1px solid transparent;
    border-radius: 4px;
    padding: 4px 8px;
    color: #cccccc;
}
QToolButton:hover {
    background-color: #3e3e42;
}
QToolButton:pressed {
    background-color: #094771;
}

/* Status bar */
QStatusBar {
    background-color: #007acc;
    color: #ffffff;
    font-weight: bold;
    border-top: 1px solid #3e3e42;
    padding: 2px 8px;
}
QStatusBar::item {
    border: none;
}

/* Dock widgets */
QDockWidget {
    titlebar-close-icon: url(none);
    titlebar-normal-icon: url(none);
    background-color: #252526;
    border: 1px solid #3e3e42;
}
QDockWidget::title {
    background-color: #2d2d30;
    padding: 6px;
    text-align: left;
    color: #cccccc;
    border-bottom: 1px solid #3e3e42;
}

/* Buttons */
QPushButton {
    background-color: #0e639c;
    color: #ffffff;
    border: 1px solid #0e639c;
    border-radius: 4px;
    padding: 6px 14px;
    font-weight: bold;
}
QPushButton:hover {
    background-color: #1177bb;
}
QPushButton:pressed {
    background-color: #094771;
}
QPushButton:disabled {
    background-color: #3e3e42;
    color: #858585;
    border-color: #3e3e42;
}

/* Sliders */
QSlider::groove:horizontal {
    background: #3e3e42;
    height: 6px;
    border-radius: 3px;
}
QSlider::handle:horizontal {
    background: #0e639c;
    border: 1px solid #0e639c;
    width: 14px;
    height: 14px;
    margin: -4px 0;
    border-radius: 7px;
}
QSlider::sub-page:horizontal {
    background: #0e639c;
    border-radius: 3px;
}

/* Labels */
QLabel {
    background: transparent;
    color: #cccccc;
}
QLabel#headerLabel {
    font-size: 15px;
    font-weight: bold;
    color: #ffffff;
    margin-bottom: 4px;
}

/* Group box */
QGroupBox {
    border: 1px solid #3e3e42;
    border-radius: 4px;
    margin-top: 12px;
    padding-top: 10px;
    color: #cccccc;
    font-weight: bold;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 4px;
}

/* Spinbox and double spinbox */
QSpinBox, QDoubleSpinBox {
    background-color: #3c3c3c;
    color: #cccccc;
    border: 1px solid #3e3e42;
    border-radius: 3px;
    padding: 2px 6px;
}
QSpinBox::up-button, QDoubleSpinBox::up-button,
QSpinBox::down-button, QDoubleSpinBox::down-button {
    subcontrol-origin: border;
    background-color: #2d2d30;
    width: 16px;
    border-left: 1px solid #3e3e42;
}
QSpinBox::up-arrow, QDoubleSpinBox::up-arrow {
    image: url(none);
    width: 8px;
    height: 8px;
}
QSpinBox::down-arrow, QDoubleSpinBox::down-arrow {
    image: url(none);
}

/* Table (Telemetry) */
QTableWidget {
    background-color: #252526;
    gridline-color: #3e3e42;
    color: #d4d4d4;
    border: 1px solid #3e3e42;
    selection-background-color: #264f78;
}
QHeaderView::section {
    background-color: #2d2d30;
    color: #cccccc;
    padding: 4px;
    border: 1px solid #3e3e42;
    font-weight: bold;
}

/* Scroll bars */
QScrollBar:horizontal, QScrollBar:vertical {
    background: #2d2d30;
    border: none;
}
QScrollBar::handle:horizontal, QScrollBar::handle:vertical {
    background: #5a5a5a;
    border-radius: 3px;
    min-width: 20px;
}
QScrollBar::add-line, QScrollBar::sub-line {
    background: none;
}
"""

LIGHT_THEME = """
QWidget {
    background-color: #ffffff;
    color: #333333;
    font-family: "Segoe UI", "Roboto", sans-serif;
    font-size: 13px;
    selection-background-color: #007acc;
    selection-color: #ffffff;
}

QMainWindow, QDialog, QFrame#centralFrame {
    background-color: #f5f5f5;
}

QMenuBar {
    background-color: #ececec;
    color: #333333;
    border-bottom: 1px solid #d4d4d4;
    padding: 2px;
}
QMenuBar::item:selected {
    background: #d0d0d0;
}

QMenu {
    background-color: #ffffff;
    color: #333333;
    border: 1px solid #c0c0c0;
}
QMenu::item:selected {
    background-color: #007acc;
    color: #ffffff;
}

QToolBar {
    background-color: #f0f0f0;
    border-bottom: 1px solid #d4d4d4;
    spacing: 6px;
}
QToolButton {
    background: transparent;
    border: 1px solid transparent;
    border-radius: 4px;
    padding: 4px 8px;
    color: #333333;
}
QToolButton:hover {
    background-color: #d0d0d0;
}
QToolButton:pressed {
    background-color: #007acc;
    color: #ffffff;
}

QStatusBar {
    background-color: #007acc;
    color: #ffffff;
    border-top: 1px solid #d4d4d4;
}

QDockWidget {
    background-color: #ffffff;
    border: 1px solid #d4d4d4;
}
QDockWidget::title {
    background-color: #ececec;
    padding: 6px;
    border-bottom: 1px solid #d4d4d4;
}

QPushButton {
    background-color: #007acc;
    color: #ffffff;
    border: none;
    border-radius: 4px;
    padding: 6px 14px;
    font-weight: bold;
}
QPushButton:hover {
    background-color: #1a8ae6;
}
QPushButton:pressed {
    background-color: #005a9e;
}
QPushButton:disabled {
    background-color: #cccccc;
    color: #888888;
}

QSlider::groove:horizontal {
    background: #d0d0d0;
    height: 6px;
    border-radius: 3px;
}
QSlider::handle:horizontal {
    background: #007acc;
    border: 1px solid #005a9e;
    width: 14px;
    height: 14px;
    margin: -4px 0;
    border-radius: 7px;
}
QSlider::sub-page:horizontal {
    background: #007acc;
    border-radius: 3px;
}

QLabel {
    background: transparent;
    color: #333333;
}
QLabel#headerLabel {
    font-size: 15px;
    font-weight: bold;
    color: #000000;
}

QGroupBox {
    border: 1px solid #d4d4d4;
    border-radius: 4px;
    margin-top: 12px;
    padding-top: 10px;
    color: #333333;
    font-weight: bold;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 4px;
}

QSpinBox, QDoubleSpinBox {
    background-color: #ffffff;
    border: 1px solid #c0c0c0;
    border-radius: 3px;
    padding: 2px 6px;
}
QTableWidget {
    background-color: #ffffff;
    gridline-color: #d4d4d4;
    selection-background-color: #007acc;
}
QHeaderView::section {
    background-color: #ececec;
    border: 1px solid #d4d4d4;
    font-weight: bold;
}
"""