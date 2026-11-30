"""Offline resource path resolution, colour palette, and global light-gradient QSS stylesheet."""

from __future__ import annotations

import os
import sys
from pathlib import Path

# Light-based premium educational palette (exact prompt specification)
PALETTE = {
    "pure_white": "#FFFFFF",
    "soft_white": "#F8FAFD",
    "light_blue": "#EAF2FF",
    "pale_teal": "#E5F5F2",
    "royal_blue": "#4779D9",
    "deep_navy": "#17324D",
    "slate": "#3B556E",
    "muted": "#647B94",
    "soft_teal": "#45A6A0",
    "muted_lavender": "#9187CB",
    "soft_emerald": "#4A9D7B",
    "warm_amber": "#D6A04B",
    "coral_error": "#D95F5F",
    "coral_bg": "#FDECEC",
    "emerald_bg": "#E8F6F0",
    "amber_bg": "#FDF5E7",
    "lavender_bg": "#F2F0FA",
    "border": "#D4E1F0",
}


def get_base_dir() -> Path:
    """Return project root in both source mode and PyInstaller frozen bundle mode."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent.parent


def asset_path(*parts: str) -> str:
    """Return absolute path to a bundled offline asset."""
    return str(get_base_dir() / "assets" / os.path.join(*parts))


GLOBAL_QSS = f"""
QMainWindow, QDialog {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 {PALETTE['pure_white']},
        stop:0.55 {PALETTE['soft_white']},
        stop:1 {PALETTE['light_blue']});
    color: {PALETTE['deep_navy']};
    font-family: "Segoe UI", "Calibri", "Arial", sans-serif;
}}

QLabel {{
    color: {PALETTE['deep_navy']};
    background: transparent;
}}

QFrame#Card {{
    background-color: rgba(255, 255, 255, 242);
    border: 1px solid {PALETTE['border']};
    border-radius: 16px;
}}

QFrame#TintedCard {{
    background-color: {PALETTE['light_blue']};
    border: 1px solid #C5D9F5;
    border-radius: 14px;
}}

QFrame#ToolboxPanel, QFrame#InstructionsPanel {{
    background-color: rgba(255, 255, 255, 238);
    border: 1px solid {PALETTE['border']};
    border-radius: 16px;
}}

QPushButton {{
    background-color: {PALETTE['pure_white']};
    color: {PALETTE['deep_navy']};
    border: 1.5px solid {PALETTE['border']};
    border-radius: 10px;
    padding: 10px 18px;
    font-size: 14px;
    font-weight: 600;
}}

QPushButton:hover {{
    background-color: {PALETTE['light_blue']};
    border-color: {PALETTE['royal_blue']};
}}

QPushButton:pressed {{
    background-color: #DCE9FD;
}}

QPushButton#PrimaryBtn {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 {PALETTE['royal_blue']}, stop:1 {PALETTE['soft_teal']});
    color: {PALETTE['pure_white']};
    border: none;
    border-radius: 12px;
    padding: 12px 24px;
    font-size: 16px;
    font-weight: 700;
}}

QPushButton#PrimaryBtn:hover {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #3B6BC8, stop:1 #3A958F);
}}

QPushButton#SuccessBtn {{
    background-color: {PALETTE['soft_emerald']};
    color: {PALETTE['pure_white']};
    border: none;
    border-radius: 10px;
    padding: 11px 18px;
    font-size: 15px;
    font-weight: 700;
}}

QPushButton#SuccessBtn:hover {{
    background-color: #3E8B6B;
}}

QPushButton#HintBtn {{
    background-color: {PALETTE['lavender_bg']};
    color: {PALETTE['deep_navy']};
    border: 1.5px solid {PALETTE['muted_lavender']};
    border-radius: 10px;
    padding: 10px 16px;
    font-size: 14px;
    font-weight: 700;
}}

QPushButton#HintBtn:hover {{
    background-color: #E7E2F7;
}}

QPushButton#DangerBtn {{
    background-color: {PALETTE['amber_bg']};
    color: {PALETTE['deep_navy']};
    border: 1.5px solid {PALETTE['warm_amber']};
    border-radius: 10px;
}}

QProgressBar {{
    background-color: #E6EEF8;
    border: none;
    border-radius: 7px;
    height: 14px;
    text-align: center;
    color: {PALETTE['deep_navy']};
    font-weight: 700;
}}

QProgressBar::chunk {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 {PALETTE['royal_blue']}, stop:1 {PALETTE['soft_emerald']});
    border-radius: 7px;
}}

QLineEdit, QComboBox {{
    background-color: {PALETTE['pure_white']};
    color: {PALETTE['deep_navy']};
    border: 1.5px solid {PALETTE['border']};
    border-radius: 8px;
    padding: 8px 12px;
    font-size: 14px;
}}

QLineEdit:focus, QComboBox:focus {{
    border-color: {PALETTE['royal_blue']};
}}
"""
