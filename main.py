#!/usr/bin/env python3
"""Entry point for LINK PATH — The Interactive Linked List Builder."""

from __future__ import annotations

import sys
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from src.app import LinkPathWindow
from src.resources import asset_path


def main() -> int:
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    app = QApplication(sys.argv)
    app.setApplicationName("LINK PATH")
    app.setOrganizationName("Class 12 CS Interactive Lab")
    app.setWindowIcon(QIcon(asset_path("icons", "app_icon.png")))

    window = LinkPathWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
