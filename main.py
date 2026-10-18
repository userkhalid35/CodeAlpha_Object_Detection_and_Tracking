# main.py
"""
Application entry point. Configures logging, exception hooks, and starts GUI.
"""
import sys
import logging
from pathlib import Path

# Safe import of torch before PySide6 on Windows to prevent DLL/C++ runtime conflicts
try:
    import torch
except ImportError:
    pass

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt

from controllers.main_controller import MainController

BASE_DIR = Path(__file__).resolve().parent


def setup_logging():
    log_format = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
    log_file = BASE_DIR / "app.log"
    logging.basicConfig(
        level=logging.INFO,
        format=log_format,
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'),
            logging.StreamHandler(sys.stdout)
        ]
    )
    # Suppress excessive ultralytics logs
    logging.getLogger("ultralytics").setLevel(logging.WARNING)


def exception_hook(exctype, value, tb):
    """Global exception handler to prevent silent crashes."""
    logging.critical("Unhandled exception", exc_info=(exctype, value, tb))
    sys.__excepthook__(exctype, value, tb)


def main():
    setup_logging()
    sys.excepthook = exception_hook

    app = QApplication(sys.argv)

    controller = MainController(app)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()