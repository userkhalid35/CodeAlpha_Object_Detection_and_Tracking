# main.py
"""
Application entry point. Configures logging, exception hooks, and starts GUI.
"""
import sys
import logging
from pathlib import Path

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt

from controllers.main_controller import MainController


def setup_logging():
    log_format = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
    log_file = Path("app.log")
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
    app.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    app.setAttribute(Qt.AA_UseHighDpiPixmaps, True)

    controller = MainController(app)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()