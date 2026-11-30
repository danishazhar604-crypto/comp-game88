"""Offline sound effects manager (default muted) with volume control."""

from __future__ import annotations

import os
from typing import Dict

from .resources import asset_path

try:
    from PySide6.QtCore import QUrl
    from PySide6.QtMultimedia import QSoundEffect
    _HAS_MULTIMEDIA = True
except Exception:
    _HAS_MULTIMEDIA = False


class SoundManager:
    """Plays local WAV sound effects offline. Muted by default per specification."""

    SOUND_FILES = {
        "node_added": "node_added.wav",
        "correct_connection": "correct_connection.wav",
        "incorrect_placement": "incorrect_placement.wav",
        "level_completed": "level_completed.wav",
        "achievement_unlocked": "achievement_unlocked.wav",
    }

    def __init__(self, enabled: bool = False, volume: float = 0.65) -> None:
        self.enabled: bool = enabled  # Default muted
        self.volume: float = max(0.0, min(1.0, volume))
        self._effects: Dict[str, object] = {}
        self._load_effects()

    def _load_effects(self) -> None:
        if not _HAS_MULTIMEDIA:
            return
        for key, fname in self.SOUND_FILES.items():
            path = asset_path("sounds", fname)
            if os.path.exists(path):
                eff = QSoundEffect()
                eff.setSource(QUrl.fromLocalFile(path))
                eff.setVolume(self.volume)
                self._effects[key] = eff

    def set_enabled(self, enabled: bool) -> None:
        self.enabled = bool(enabled)

    def set_volume(self, volume: float) -> None:
        self.volume = max(0.0, min(1.0, volume))
        if _HAS_MULTIMEDIA:
            for eff in self._effects.values():
                eff.setVolume(self.volume)  # type: ignore[attr-defined]

    def play(self, key: str) -> None:
        if not self.enabled or not _HAS_MULTIMEDIA:
            return
        eff = self._effects.get(key)
        if eff is not None:
            eff.setVolume(self.volume)  # type: ignore[attr-defined]
            eff.play()  # type: ignore[attr-defined]
