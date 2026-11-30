"""Home Screen, How to Play, Game Modes, Classroom Setup, Settings, and Graphical Results screens."""

from __future__ import annotations

import math
from typing import Callable, List

from PySide6.QtCore import QPointF, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QFont, QIcon, QPainter, QPen, QPixmap
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QProgressBar,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from .game_modes import CORE_CHALLENGES, GameMode
from .linked_list_engine import LinkedListType
from .resources import PALETTE, asset_path
from .scoring import ClassroomSession, ScoreBreakdown
from .sound_manager import SoundManager


class AnimatedBackdropWidget(QWidget):
    """Subtle softly animated node-connection background behind the Home Screen."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._phase = 0.0
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(40)

    def _tick(self) -> None:
        self._phase = (self._phase + 0.02) % (2 * math.pi)
        self.update()

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        pts = [
            QPointF(w * 0.08, h * 0.22 + math.sin(self._phase) * 10),
            QPointF(w * 0.24, h * 0.14 + math.cos(self._phase * 0.9) * 12),
            QPointF(w * 0.85, h * 0.18 + math.sin(self._phase + 1.2) * 11),
            QPointF(w * 0.92, h * 0.78 + math.cos(self._phase + 0.5) * 10),
            QPointF(w * 0.12, h * 0.84 + math.sin(self._phase + 2.0) * 9),
        ]
        p.setPen(QPen(QColor(71, 121, 217, 35), 2.0))
        for i in range(len(pts) - 1):
            p.drawLine(pts[i], pts[i + 1])
        for i, pt in enumerate(pts):
            col = QColor(69, 166, 160, 48) if i % 2 else QColor(71, 121, 217, 45)
            p.setBrush(col)
            p.setPen(Qt.PenStyle.NoPen)
            p.drawEllipse(pt, 14, 14)


class HomeScreen(AnimatedBackdropWidget):
    """Main Home Screen with hero illustration, title, tagline, and game navigation."""

    start_game_clicked = Signal()
    game_modes_clicked = Signal()
    classroom_mode_clicked = Signal()
    how_to_play_clicked = Signal()
    settings_clicked = Signal()
    exit_clicked = Signal()

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        root = QHBoxLayout(self)
        root.setContentsMargins(48, 36, 48, 36)
        root.setSpacing(36)

        # Left column: Branding & Navigation Buttons
        left = QVBoxLayout()
        left.setSpacing(14)
        left.addStretch()

        badge = QLabel("CLASS 12 COMPUTER SCIENCE  ·  INTERACTIVE LAB")
        badge.setStyleSheet(
            f"background: {PALETTE['light_blue']}; color: {PALETTE['royal_blue']}; "
            f"border: 1px solid #C6DAF8; border-radius: 14px; padding: 6px 14px; "
            f"font-size: 12px; font-weight: 700;"
        )
        badge.setFixedWidth(365)
        left.addWidget(badge)

        title = QLabel("LINK PATH")
        title.setStyleSheet(f"font-size: 52px; font-weight: 800; color: {PALETTE['deep_navy']}; letter-spacing: 1px;")
        left.addWidget(title)

        sub = QLabel("THE INTERACTIVE LINKED LIST BUILDER")
        sub.setStyleSheet(f"font-size: 18px; font-weight: 700; color: {PALETTE['royal_blue']};")
        left.addWidget(sub)

        tag = QLabel("CONNECT THE NODES. BUILD THE PATH. MASTER THE POINTERS.")
        tag.setWordWrap(True)
        tag.setStyleSheet(f"font-size: 14px; font-weight: 600; color: {PALETTE['slate']}; margin-bottom: 12px;")
        left.addWidget(tag)

        btn_start = QPushButton("  START GAME")
        btn_start.setObjectName("PrimaryBtn")
        btn_start.setIcon(QIcon(asset_path("icons", "start.png")))
        btn_start.setFixedHeight(54)
        btn_start.clicked.connect(self.start_game_clicked.emit)
        left.addWidget(btn_start)

        row_btns = QGridLayout()
        row_btns.setSpacing(10)
        b_modes = QPushButton("Game Modes")
        b_class = QPushButton("Classroom Mode")
        b_how = QPushButton("How to Play")
        b_set = QPushButton("Settings")
        b_exit = QPushButton("Exit")
        b_exit.setObjectName("DangerBtn")

        b_modes.clicked.connect(self.game_modes_clicked.emit)
        b_class.clicked.connect(self.classroom_mode_clicked.emit)
        b_how.clicked.connect(self.how_to_play_clicked.emit)
        b_set.clicked.connect(self.settings_clicked.emit)
        b_exit.clicked.connect(self.exit_clicked.emit)

        row_btns.addWidget(b_modes, 0, 0)
        row_btns.addWidget(b_class, 0, 1)
        row_btns.addWidget(b_how, 1, 0)
        row_btns.addWidget(b_set, 1, 1)
        row_btns.addWidget(b_exit, 2, 0, 1, 2)
        left.addLayout(row_btns)
        left.addStretch()

        # Right column: Custom Hero Illustration Card + Train Analogy Mini Card
        right = QVBoxLayout()
        right.setSpacing(16)
        right.addStretch()

        hero_card = QFrame()
        hero_card.setObjectName("Card")
        hc_lay = QVBoxLayout(hero_card)
        hc_lay.setContentsMargins(16, 16, 16, 16)
        hero_lbl = QLabel()
        pix = QPixmap(asset_path("images", "hero_illustration.png"))
        if not pix.isNull():
            hero_lbl.setPixmap(pix.scaled(620, 355, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        hero_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hc_lay.addWidget(hero_lbl)

        analogy_row = QHBoxLayout()
        train_lbl = QLabel()
        tpix = QPixmap(asset_path("images", "train_analogy.png"))
        if not tpix.isNull():
            train_lbl.setPixmap(tpix.scaled(160, 96, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        analogy_txt = QLabel(
            "<b>Textbook Analogy:</b> Like coupled train carriages, every node carries <b>Data</b> "
            "and a <b>Pointer</b> linking it dynamically to the next node."
        )
        analogy_txt.setWordWrap(True)
        analogy_txt.setStyleSheet(f"font-size: 13px; color: {PALETTE['slate']};")
        analogy_row.addWidget(train_lbl)
        analogy_row.addWidget(analogy_txt, 1)
        hc_lay.addLayout(analogy_row)

        right.addWidget(hero_card)
        right.addStretch()

        root.addLayout(left, 4)
        root.addLayout(right, 6)


class GameModeScreen(QWidget):
    """Select among Build, Mystery, Repair, Traversal, and Random Challenge modes + Linked List type."""

    mode_selected = Signal(GameMode, LinkedListType)
    back_clicked = Signal()

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(42, 28, 42, 28)
        lay.setSpacing(18)

        top = QHBoxLayout()
        b_back = QPushButton("← Back to Home")
        b_back.clicked.connect(self.back_clicked.emit)
        top.addWidget(b_back)
        title = QLabel("Choose Game Mode & Linked List Challenge")
        title.setStyleSheet(f"font-size: 26px; font-weight: 800; color: {PALETTE['deep_navy']};")
        top.addWidget(title)
        top.addStretch()
        lay.addLayout(top)

        # Linked List selector bar
        sel_bar = QFrame()
        sel_bar.setObjectName("TintedCard")
        sb_lay = QHBoxLayout(sel_bar)
        sb_lay.setContentsMargins(16, 12, 16, 12)
        sb_lay.addWidget(QLabel("<b>Target Structure:</b>"))
        self.type_combo = QComboBox()
        for lt in LinkedListType:
            self.type_combo.addItem(lt.display_name, lt)
        self.type_combo.setMinimumWidth(260)
        sb_lay.addWidget(self.type_combo)
        sb_lay.addStretch()
        lay.addWidget(sel_bar)

        # 5 Mode cards in grid
        grid = QGridLayout()
        grid.setSpacing(16)
        illus_map = {
            GameMode.BUILD: "singly_illustration.png",
            GameMode.MYSTERY: "doubly_illustration.png",
            GameMode.REPAIR: "circular_illustration.png",
            GameMode.TRAVERSAL: "circular_doubly_illustration.png",
            GameMode.RANDOM: "hero_illustration.png",
        }
        for idx, mode in enumerate(GameMode):
            card = QFrame()
            card.setObjectName("Card")
            cl = QVBoxLayout(card)
            cl.setContentsMargins(18, 16, 18, 16)
            cl.setSpacing(8)

            img_l = QLabel()
            p = QPixmap(asset_path("images", illus_map[mode]))
            if not p.isNull():
                img_l.setPixmap(p.scaled(220, 110, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
            img_l.setAlignment(Qt.AlignmentFlag.AlignCenter)
            cl.addWidget(img_l)

            t = QLabel(mode.title)
            t.setStyleSheet(f"font-size: 18px; font-weight: 800; color: {PALETTE['royal_blue']};")
            d = QLabel(mode.description)
            d.setWordWrap(True)
            d.setStyleSheet(f"font-size: 13px; color: {PALETTE['slate']};")
            btn = QPushButton(f"Play {mode.title}")
            btn.setObjectName("PrimaryBtn")
            btn.clicked.connect(lambda _=False, m=mode: self._launch(m))

            cl.addWidget(t)
            cl.addWidget(d)
            cl.addStretch()
            cl.addWidget(btn)
            grid.addWidget(card, idx // 3, idx % 3)

        lay.addLayout(grid, 1)

    def _launch(self, mode: GameMode) -> None:
        lt = self.type_combo.currentData()
        self.mode_selected.emit(mode, lt)


class ClassroomSetupScreen(QWidget):
    """Configure Individual or 2-, 3-, or 4-Team Classroom Mode."""

    session_started = Signal(object)  # ClassroomSession
    back_clicked = Signal()

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(48, 32, 48, 32)
        lay.setSpacing(18)

        top = QHBoxLayout()
        b_back = QPushButton("← Back to Home")
        b_back.clicked.connect(self.back_clicked.emit)
        top.addWidget(b_back)
        title = QLabel("Classroom Mode Setup")
        title.setStyleSheet(f"font-size: 28px; font-weight: 800; color: {PALETTE['deep_navy']};")
        top.addWidget(title)
        top.addStretch()
        lay.addLayout(top)

        card = QFrame()
        card.setObjectName("Card")
        cl = QVBoxLayout(card)
        cl.setContentsMargins(28, 24, 28, 24)
        cl.setSpacing(14)

        cl.addWidget(QLabel("<b>Select Participation Format (No accounts or internet required):</b>"))
        self.count_combo = QComboBox()
        self.count_combo.addItem("Individual Mode (1 Student)", 1)
        self.count_combo.addItem("Two-Team Mode (2 Teams)", 2)
        self.count_combo.addItem("Three-Team Mode (3 Teams)", 3)
        self.count_combo.addItem("Four-Team Mode (4 Teams)", 4)
        self.count_combo.currentIndexChanged.connect(self._update_inputs)
        cl.addWidget(self.count_combo)

        self.name_inputs: List[QLineEdit] = []
        for i in range(4):
            inp = QLineEdit(f"Team {['Alpha', 'Beta', 'Gamma', 'Delta'][i]}")
            inp.setPlaceholderText(f"Enter Team {i + 1} name")
            cl.addWidget(inp)
            self.name_inputs.append(inp)

        self._update_inputs()

        btn_go = QPushButton("Start Classroom Session")
        btn_go.setObjectName("PrimaryBtn")
        btn_go.setFixedHeight(48)
        btn_go.clicked.connect(self._start)
        cl.addWidget(btn_go)

        lay.addWidget(card)
        lay.addStretch()

    def _update_inputs(self) -> None:
        cnt = self.count_combo.currentData() or 1
        for i, inp in enumerate(self.name_inputs):
            inp.setVisible(i < cnt)
            if cnt == 1 and i == 0:
                inp.setText("Student")

    def _start(self) -> None:
        cnt = self.count_combo.currentData() or 1
        names = [self.name_inputs[i].text().strip() or f"Team {i + 1}" for i in range(cnt)]
        self.session_started.emit(ClassroomSession(names))


class ResultsScreen(QWidget):
    """Graphical Results screen with 100-point rubric bars, achievement badge, and Classroom leaderboard."""

    next_challenge_clicked = Signal()
    retry_clicked = Signal()
    home_clicked = Signal()

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._lay = QVBoxLayout(self)
        self._lay.setContentsMargins(44, 28, 44, 28)
        self._lay.setSpacing(16)

    def show_results(
        self,
        challenge_title: str,
        breakdown: ScoreBreakdown,
        correct_conns: int,
        incorrect_conns: int,
        hints_used: int,
        session: ClassroomSession,
    ) -> None:
        while self._lay.count():
            item = self._lay.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        head = QLabel(f"Results — {challenge_title}")
        head.setStyleSheet(f"font-size: 28px; font-weight: 800; color: {PALETTE['deep_navy']};")
        self._lay.addWidget(head)

        main_row = QHBoxLayout()
        main_row.setSpacing(20)

        # Left card: Badge & Total Score
        badge_card = QFrame()
        badge_card.setObjectName("Card")
        bl = QVBoxLayout(badge_card)
        bl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        bl.setContentsMargins(24, 24, 24, 24)
        bl.setSpacing(10)

        b_img = QLabel()
        bp = QPixmap(asset_path("badges", breakdown.badge_file))
        if not bp.isNull():
            b_img.setPixmap(bp.scaled(168, 168, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        b_img.setAlignment(Qt.AlignmentFlag.AlignCenter)
        bl.addWidget(b_img)

        b_title = QLabel(breakdown.badge_title)
        b_title.setStyleSheet(f"font-size: 22px; font-weight: 800; color: {PALETTE['soft_emerald']};")
        b_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        bl.addWidget(b_title)

        score_lbl = QLabel(f"{breakdown.total} / 100  ({breakdown.total}%)")
        score_lbl.setStyleSheet(f"font-size: 32px; font-weight: 800; color: {PALETTE['royal_blue']};")
        score_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        bl.addWidget(score_lbl)

        stats = QLabel(f"Correct links: {correct_conns}   ·   Errors: {incorrect_conns}   ·   Hints used: {hints_used}")
        stats.setStyleSheet(f"font-size: 13px; color: {PALETTE['slate']};")
        bl.addWidget(stats)
        main_row.addWidget(badge_card, 4)

        # Right card: Rubric Breakdown + Improvement Notes + Team Comparison
        det_card = QFrame()
        det_card.setObjectName("Card")
        dl = QVBoxLayout(det_card)
        dl.setContentsMargins(24, 20, 24, 20)
        dl.setSpacing(10)

        criteria = [
            ("Correct Node Type", breakdown.node_type_marks, 20),
            ("Correct Node Arrangement", breakdown.arrangement_marks, 20),
            ("Pointer Directions", breakdown.pointer_dir_marks, 25),
            ("START / HEAD Connections", breakdown.head_marks, 15),
            ("NULL / Circular Connections", breakdown.end_circular_marks, 20),
        ]
        for label, got, mx in criteria:
            row = QHBoxLayout()
            l_w = QLabel(f"<b>{label}</b> ({got}/{mx})")
            l_w.setFixedWidth(250)
            bar = QProgressBar()
            bar.setMaximum(mx)
            bar.setValue(got)
            row.addWidget(l_w)
            row.addWidget(bar, 1)
            dl.addLayout(row)

        if breakdown.areas_to_improve:
            imp = QLabel("<b>Areas to Improve:</b><br>• " + "<br>• ".join(breakdown.areas_to_improve))
            imp.setWordWrap(True)
            imp.setStyleSheet(f"background: {PALETTE['amber_bg']}; padding: 10px; border-radius: 8px; font-size: 13px;")
            dl.addWidget(imp)

        if session.is_team_mode:
            board_lines = [f"{i + 1}. {t.name}: {t.total_score} pts ({t.levels_completed} completed)" for i, t in enumerate(session.ranked_teams())]
            sb = QLabel("<b>Classroom Scoreboard:</b><br>" + "<br>".join(board_lines))
            sb.setStyleSheet(f"background: {PALETTE['light_blue']}; padding: 10px; border-radius: 8px; font-size: 13px;")
            dl.addWidget(sb)

        main_row.addWidget(det_card, 6)
        self._lay.addLayout(main_row, 1)

        btns = QHBoxLayout()
        b_home = QPushButton("Home Screen")
        b_retry = QPushButton("Retry Challenge")
        b_next = QPushButton("Next Challenge →")
        b_next.setObjectName("PrimaryBtn")
        b_home.clicked.connect(self.home_clicked.emit)
        b_retry.clicked.connect(self.retry_clicked.emit)
        b_next.clicked.connect(self.next_challenge_clicked.emit)
        btns.addWidget(b_home)
        btns.addWidget(b_retry)
        btns.addStretch()
        btns.addWidget(b_next)
        self._lay.addLayout(btns)


class HowToPlayDialog(QDialog):
    """Clean educational instructions modal with visual structure summary."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("How to Play — LINK PATH")
        self.resize(680, 480)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(24, 22, 24, 22)
        lay.setSpacing(12)

        t = QLabel("How to Play LINK PATH")
        t.setStyleSheet(f"font-size: 24px; font-weight: 800; color: {PALETTE['deep_navy']};")
        lay.addWidget(t)

        steps = QLabel(
            "<b>1. Drag Nodes onto the Workspace:</b> Pick Singly (Data | Next) or Doubly (Prev | Data | Next) "
            "nodes from the left toolbox and drop them onto the slots.<br><br>"
            "<b>2. Connect Pointers:</b> Select a pointer tool (→, ←, ↔, or ↻), then click a source node and click the destination node.<br><br>"
            "<b>3. Attach HEAD &amp; NULL:</b> Drag HEAD onto the first node. For linear lists, drag NULL onto the outer end(s). "
            "For circular lists, connect the last node back to HEAD!<br><br>"
            "<b>4. Right-Click to Remove:</b> Right-click any node or arrow to remove it and rebuild.<br><br>"
            "<b>5. Immediate Validation:</b> Incompatible blocks bounce back automatically with a helpful explanation."
        )
        steps.setWordWrap(True)
        steps.setStyleSheet(f"font-size: 14px; color: {PALETTE['slate']}; background: white; padding: 16px; border-radius: 12px;")
        lay.addWidget(steps)

        btn = QPushButton("Got It!")
        btn.setObjectName("PrimaryBtn")
        btn.clicked.connect(self.accept)
        lay.addWidget(btn, alignment=Qt.AlignmentFlag.AlignRight)


class SettingsDialog(QDialog):
    """Sound ON/OFF (default muted), volume slider, and full-screen toggle."""

    def __init__(self, sound: SoundManager, toggle_fullscreen_cb: Callable[[], None], parent=None) -> None:
        super().__init__(parent)
        self.sound = sound
        self.setWindowTitle("Settings — LINK PATH")
        self.resize(440, 290)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(24, 22, 24, 22)
        lay.setSpacing(16)

        t = QLabel("Audio & Display Settings")
        t.setStyleSheet(f"font-size: 22px; font-weight: 800; color: {PALETTE['deep_navy']};")
        lay.addWidget(t)

        self.chk_sound = QCheckBox("Enable Sound Effects (Default: Muted)")
        self.chk_sound.setChecked(sound.enabled)
        self.chk_sound.toggled.connect(sound.set_enabled)
        lay.addWidget(self.chk_sound)

        vol_row = QHBoxLayout()
        vol_row.addWidget(QLabel("Volume:"))
        self.slider = QSlider(Qt.Orientation.Horizontal)
        self.slider.setRange(0, 100)
        self.slider.setValue(int(sound.volume * 100))
        self.slider.valueChanged.connect(lambda v: sound.set_volume(v / 100.0))
        vol_row.addWidget(self.slider, 1)
        lay.addLayout(vol_row)

        btn_fs = QPushButton("Toggle Full-Screen Mode (F11)")
        btn_fs.clicked.connect(toggle_fullscreen_cb)
        lay.addWidget(btn_fs)

        btn_close = QPushButton("Save & Close")
        btn_close.setObjectName("PrimaryBtn")
        btn_close.clicked.connect(self.accept)
        lay.addWidget(btn_close, alignment=Qt.AlignmentFlag.AlignRight)
