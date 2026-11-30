"""Main PySide6 desktop window assembling the 3-panel Linked List Builder and all screens."""

from __future__ import annotations

from typing import List, Optional

from PySide6.QtCore import QMimeData, Qt
from PySide6.QtGui import QDrag, QIcon, QKeySequence, QPixmap, QShortcut
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from .game_modes import (
    CORE_CHALLENGES,
    ChallengeSpec,
    GameMode,
    HintManager,
    generate_random_challenge,
    get_challenge_by_type,
)
from .linked_list_engine import LinkedListType
from .main_menu import (
    ClassroomSetupScreen,
    GameModeScreen,
    HomeScreen,
    HowToPlayDialog,
    ResultsScreen,
    SettingsDialog,
)
from .resources import GLOBAL_QSS, PALETTE, asset_path
from .scoring import ClassroomSession, calculate_score
from .sound_manager import SoundManager
from .validation import (
    ARROW_BACKWARD,
    ARROW_BIDIRECTIONAL,
    ARROW_CIRCULAR,
    ARROW_FORWARD,
    DOUBLY_NODE,
    MARKER_HEAD,
    MARKER_NULL,
    SINGLY_NODE,
)
from .workspace import WorkspaceView


class DraggableBlockButton(QPushButton):
    """Toolbox button that initiates drag-and-drop with `kind:value` MIME payload."""

    def __init__(self, label: str, payload: str, accent_hex: str, icon_name: Optional[str] = None, parent=None) -> None:
        super().__init__(label, parent)
        self.payload = payload
        if icon_name:
            self.setIcon(QIcon(asset_path("icons", icon_name)))
        self.setStyleSheet(
            f"QPushButton {{ background: white; color: {PALETTE['deep_navy']}; "
            f"border: 1.5px solid {accent_hex}; border-radius: 10px; padding: 8px 10px; "
            f"font-size: 13px; font-weight: 700; text-align: left; }}"
            f"QPushButton:hover {{ background: {PALETTE['light_blue']}; }}"
        )

    def mouseMoveEvent(self, event) -> None:
        if event.buttons() & Qt.MouseButton.LeftButton:
            drag = QDrag(self)
            mime = QMimeData()
            mime.setText(self.payload)
            drag.setMimeData(mime)
            drag.exec(Qt.DropAction.CopyAction)
        super().mouseMoveEvent(event)


class LinkPathWindow(QMainWindow):
    """Top-level desktop window for LINK PATH — The Interactive Linked List Builder."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("LINK PATH — The Interactive Linked List Builder")
        self.setWindowIcon(QIcon(asset_path("icons", "app_icon.png")))
        self.resize(1366, 780)
        self.setMinimumSize(1240, 700)
        self.setStyleSheet(GLOBAL_QSS)

        self.sound = SoundManager(enabled=False, volume=0.65)
        self.session = ClassroomSession(["Student"])
        self.challenge_index = 0
        self.current_challenge: ChallengeSpec = CORE_CHALLENGES[0]
        self.hint_mgr = HintManager(self.current_challenge.hints)

        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        # Screens
        self.home_screen = HomeScreen()
        self.modes_screen = GameModeScreen()
        self.classroom_screen = ClassroomSetupScreen()
        self.results_screen = ResultsScreen()
        self.game_screen = self._build_game_screen()

        self.stack.addWidget(self.home_screen)       # 0
        self.stack.addWidget(self.modes_screen)      # 1
        self.stack.addWidget(self.classroom_screen)  # 2
        self.stack.addWidget(self.game_screen)       # 3
        self.stack.addWidget(self.results_screen)    # 4

        # Wire navigation signals
        self.home_screen.start_game_clicked.connect(lambda: self.start_challenge(CORE_CHALLENGES[0]))
        self.home_screen.game_modes_clicked.connect(lambda: self.stack.setCurrentWidget(self.modes_screen))
        self.home_screen.classroom_mode_clicked.connect(lambda: self.stack.setCurrentWidget(self.classroom_screen))
        self.home_screen.how_to_play_clicked.connect(self._open_how_to_play)
        self.home_screen.settings_clicked.connect(self._open_settings)
        self.home_screen.exit_clicked.connect(self.close)

        self.modes_screen.back_clicked.connect(lambda: self.stack.setCurrentWidget(self.home_screen))
        self.modes_screen.mode_selected.connect(self._on_mode_selected)

        self.classroom_screen.back_clicked.connect(lambda: self.stack.setCurrentWidget(self.home_screen))
        self.classroom_screen.session_started.connect(self._on_classroom_started)

        self.results_screen.home_clicked.connect(lambda: self.stack.setCurrentWidget(self.home_screen))
        self.results_screen.retry_clicked.connect(lambda: self.start_challenge(self.current_challenge))
        self.results_screen.next_challenge_clicked.connect(self._next_challenge)

        # F11 full-screen shortcut
        QShortcut(QKeySequence("F11"), self).activated.connect(self.toggle_fullscreen)

    def _build_game_screen(self) -> QWidget:
        page = QWidget()
        outer = QVBoxLayout(page)
        outer.setContentsMargins(16, 12, 16, 14)
        outer.setSpacing(10)

        # Top Bar: Home, Challenge Selector, Team Banner, Settings
        topbar = QHBoxLayout()
        b_home = QPushButton("← Home")
        b_home.clicked.connect(lambda: self.stack.setCurrentWidget(self.home_screen))
        topbar.addWidget(b_home)

        self.lbl_topbar_title = QLabel("LINK PATH")
        self.lbl_topbar_title.setStyleSheet(f"font-size: 20px; font-weight: 800; color: {PALETTE['deep_navy']};")
        topbar.addWidget(self.lbl_topbar_title)
        topbar.addStretch()

        self.lbl_team_banner = QLabel("")
        self.lbl_team_banner.setStyleSheet(
            f"background: {PALETTE['emerald_bg']}; color: {PALETTE['deep_navy']}; "
            f"border: 1px solid {PALETTE['soft_emerald']}; border-radius: 10px; "
            f"padding: 6px 14px; font-weight: 700;"
        )
        topbar.addWidget(self.lbl_team_banner)

        b_set = QPushButton("Settings")
        b_set.clicked.connect(self._open_settings)
        topbar.addWidget(b_set)
        outer.addLayout(topbar)

        # 3-Panel Body: Left Toolbox | Centre Workspace | Right Challenge Instructions
        body = QHBoxLayout()
        body.setSpacing(14)

        # ---- LEFT PANEL: COMPONENT TOOLBOX ----
        left_scroll = QScrollArea()
        left_scroll.setWidgetResizable(True)
        left_scroll.setFixedWidth(258)
        left_scroll.setFrameShape(QFrame.Shape.NoFrame)

        left_panel = QFrame()
        left_panel.setObjectName("ToolboxPanel")
        ll = QVBoxLayout(left_panel)
        ll.setContentsMargins(12, 14, 12, 14)
        ll.setSpacing(8)

        ll.addWidget(QLabel("<b>COMPONENT TOOLBOX</b>"))
        ll.addWidget(QLabel("<span style='color:#4779D9;font-weight:700;'>Singly Nodes (Data | Next)</span>"))
        s_grid = QGridLayout()
        s_grid.setSpacing(6)
        for idx, val in enumerate(["A", "B", "C", "D", "E", "10", "20", "30", "40"]):
            btn = DraggableBlockButton(f"  {val} | Next", f"{SINGLY_NODE}:{val}", PALETTE["royal_blue"])
            s_grid.addWidget(btn, idx // 2, idx % 2)
        ll.addLayout(s_grid)

        ll.addWidget(QLabel("<span style='color:#45A6A0;font-weight:700;'>Doubly Nodes (Prev | Data | Next)</span>"))
        d_grid = QGridLayout()
        d_grid.setSpacing(6)
        for idx, val in enumerate(["A", "B", "C", "D", "E", "10", "20", "30", "40"]):
            btn = DraggableBlockButton(f"⇄ {val}", f"{DOUBLY_NODE}:{val}", PALETTE["soft_teal"])
            d_grid.addWidget(btn, idx // 2, idx % 2)
        ll.addLayout(d_grid)

        ll.addWidget(QLabel("<span style='color:#17324D;font-weight:700;'>Pointer Tools (Click to Link)</span>"))
        ptr_specs = [
            ("Forward Arrow (→)", ARROW_FORWARD, PALETTE["royal_blue"], "next.png"),
            ("Backward Arrow (←)", ARROW_BACKWARD, PALETTE["soft_teal"], "prev.png"),
            ("Bidirectional (↔)", ARROW_BIDIRECTIONAL, PALETTE["muted_lavender"], "next.png"),
            ("Circular Loop (↻)", ARROW_CIRCULAR, PALETTE["soft_emerald"], "reset.png"),
        ]
        for lbl, kind, col, ico in ptr_specs:
            b = DraggableBlockButton(lbl, f"{kind}:", col, icon_name=ico)
            b.clicked.connect(lambda _=False, k=kind: self.workspace.set_active_pointer_tool(k))
            ll.addWidget(b)

        ll.addWidget(QLabel("<span style='color:#D6A04B;font-weight:700;'>Special Markers (Drag to Node)</span>"))
        ll.addWidget(DraggableBlockButton("HEAD Pointer", f"{MARKER_HEAD}:HEAD", PALETTE["deep_navy"], "head.png"))
        ll.addWidget(DraggableBlockButton("NULL Endpoint", f"{MARKER_NULL}:NULL", PALETTE["warm_amber"], "null.png"))
        ll.addStretch()

        left_scroll.setWidget(left_panel)
        body.addWidget(left_scroll)

        # ---- CENTRE PANEL: INTERACTIVE WORKSPACE ----
        self.workspace = WorkspaceView(self.sound)
        self.workspace.workspace_changed.connect(self._update_progress_bar)
        body.addWidget(self.workspace, 1)

        # ---- RIGHT PANEL: CHALLENGE INSTRUCTIONS ----
        right_panel = QFrame()
        right_panel.setObjectName("InstructionsPanel")
        right_panel.setFixedWidth(308)
        rl = QVBoxLayout(right_panel)
        rl.setContentsMargins(16, 16, 16, 16)
        rl.setSpacing(10)

        self.lbl_ch_title = QLabel("Challenge 1")
        self.lbl_ch_title.setWordWrap(True)
        self.lbl_ch_title.setStyleSheet(f"font-size: 18px; font-weight: 800; color: {PALETTE['deep_navy']};")
        rl.addWidget(self.lbl_ch_title)

        self.lbl_ch_type = QLabel("Singly Linked List")
        self.lbl_ch_type.setStyleSheet(
            f"background: {PALETTE['light_blue']}; color: {PALETTE['royal_blue']}; "
            f"padding: 5px 10px; border-radius: 8px; font-weight: 700;"
        )
        rl.addWidget(self.lbl_ch_type)

        self.lbl_ref_img = QLabel()
        self.lbl_ref_img.setAlignment(Qt.AlignmentFlag.AlignCenter)
        rl.addWidget(self.lbl_ref_img)

        self.lbl_ch_instr = QLabel("")
        self.lbl_ch_instr.setWordWrap(True)
        self.lbl_ch_instr.setStyleSheet(f"font-size: 13px; color: {PALETTE['slate']};")
        rl.addWidget(self.lbl_ch_instr)

        self.lbl_expected = QLabel("")
        self.lbl_expected.setWordWrap(True)
        self.lbl_expected.setStyleSheet(
            f"background: {PALETTE['soft_white']}; border: 1px solid {PALETTE['border']}; "
            f"border-radius: 8px; padding: 8px; font-weight: 700; font-size: 13px;"
        )
        rl.addWidget(self.lbl_expected)

        self.progress_bar = QProgressBar()
        self.progress_bar.setFormat("Nodes Placed: %v / %m")
        rl.addWidget(self.progress_bar)

        self.lbl_hint_card = QLabel("Need help? Click Hint for a progressive clue.")
        self.lbl_hint_card.setWordWrap(True)
        self.lbl_hint_card.setStyleSheet(
            f"background: {PALETTE['lavender_bg']}; border: 1px solid {PALETTE['muted_lavender']}; "
            f"border-radius: 10px; padding: 10px; font-size: 12.5px;"
        )
        rl.addWidget(self.lbl_hint_card)

        # Traversal buttons (especially helpful in Traversal Mode)
        trav_row = QHBoxLayout()
        b_tf = QPushButton("Traverse →")
        b_tb = QPushButton("← Traverse")
        b_tf.clicked.connect(lambda: self.workspace.play_traversal_animation("forward"))
        b_tb.clicked.connect(lambda: self.workspace.play_traversal_animation("backward"))
        trav_row.addWidget(b_tf)
        trav_row.addWidget(b_tb)
        rl.addLayout(trav_row)

        rl.addStretch()

        b_hint = QPushButton("  Hint")
        b_hint.setObjectName("HintBtn")
        b_hint.setIcon(QIcon(asset_path("icons", "hint.png")))
        b_hint.clicked.connect(self._show_next_hint)
        rl.addWidget(b_hint)

        b_check = QPushButton("  Check Path")
        b_check.setObjectName("SuccessBtn")
        b_check.setIcon(QIcon(asset_path("icons", "check.png")))
        b_check.clicked.connect(self._on_check_path)
        rl.addWidget(b_check)

        b_reset = QPushButton("  Reset Workspace")
        b_reset.setIcon(QIcon(asset_path("icons", "reset.png")))
        b_reset.clicked.connect(lambda: self.start_challenge(self.current_challenge))
        rl.addWidget(b_reset)

        body.addWidget(right_panel)
        outer.addLayout(body, 1)
        return page

    def start_challenge(self, challenge: ChallengeSpec) -> None:
        self.current_challenge = challenge
        self.hint_mgr = HintManager(challenge.hints)
        self.lbl_topbar_title.setText(f"LINK PATH  ·  {challenge.mode.title}")
        self.lbl_ch_title.setText(challenge.title)
        self.lbl_ch_type.setText("Mystery Structure — Identify It!" if challenge.mode == GameMode.MYSTERY else challenge.list_type.display_name)
        self.lbl_ch_instr.setText(challenge.instruction)
        self.lbl_expected.setText(
            f"Target Nodes ({len(challenge.expected_values)}): {', '.join(challenge.expected_values)}\n"
            + ("" if challenge.mode == GameMode.MYSTERY else f"Expected: {challenge.expected_display}")
        )
        self.lbl_hint_card.setText("Need help? Click Hint for a progressive clue.")

        pix = QPixmap(asset_path("images", challenge.illustration_file))
        if not pix.isNull() and challenge.mode != GameMode.MYSTERY:
            self.lbl_ref_img.setPixmap(pix.scaled(260, 118, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
            self.lbl_ref_img.show()
        else:
            self.lbl_ref_img.hide()

        self._refresh_team_banner()
        self.workspace.load_challenge(challenge)
        self.stack.setCurrentWidget(self.game_screen)

    def _refresh_team_banner(self) -> None:
        if self.session.is_team_mode:
            t = self.session.current_team
            self.lbl_team_banner.setText(f"Active Turn: {t.name}  |  Score: {t.total_score}")
            self.lbl_team_banner.show()
        else:
            self.lbl_team_banner.hide()

    def _update_progress_bar(self, placed: int, required: int) -> None:
        self.progress_bar.setMaximum(max(1, required))
        self.progress_bar.setValue(min(placed, required))

    def _show_next_hint(self) -> None:
        num, txt = self.hint_mgr.next_hint()
        self.lbl_hint_card.setText(f"<b>Hint {num}:</b> {txt}")

    def _on_check_path(self) -> None:
        res = self.workspace.check_path()
        breakdown = calculate_score(res)
        self.session.record_turn(
            score=breakdown.total,
            correct_conns=res.correct_connections,
            incorrect_conns=res.incorrect_connections,
            hints_used=self.hint_mgr.hints_used,
            completed=res.is_valid,
        )
        if breakdown.total >= 75:
            self.sound.play("achievement_unlocked")
        if res.is_valid:
            self.results_screen.show_results(
                challenge_title=self.current_challenge.title,
                breakdown=breakdown,
                correct_conns=res.correct_connections,
                incorrect_conns=res.incorrect_connections,
                hints_used=self.hint_mgr.hints_used,
                session=self.session,
            )
            if self.session.is_team_mode:
                self.session.next_turn()
            self.stack.setCurrentWidget(self.results_screen)

    def _on_mode_selected(self, mode: GameMode, list_type: LinkedListType) -> None:
        if mode == GameMode.RANDOM:
            ch = generate_random_challenge()
        else:
            ch = get_challenge_by_type(list_type, mode=mode)
        self.start_challenge(ch)

    def _on_classroom_started(self, session: ClassroomSession) -> None:
        self.session = session
        self.challenge_index = 0
        self.start_challenge(CORE_CHALLENGES[0])

    def _next_challenge(self) -> None:
        if self.current_challenge.mode == GameMode.RANDOM:
            self.start_challenge(generate_random_challenge())
            return
        self.challenge_index = (self.challenge_index + 1) % len(CORE_CHALLENGES)
        nxt = get_challenge_by_type(CORE_CHALLENGES[self.challenge_index].list_type, mode=self.current_challenge.mode)
        self.start_challenge(nxt)

    def _open_how_to_play(self) -> None:
        HowToPlayDialog(self).exec()

    def _open_settings(self) -> None:
        SettingsDialog(self.sound, self.toggle_fullscreen, self).exec()

    def toggle_fullscreen(self) -> None:
        if self.isFullScreen():
            self.showNormal()
        else:
            self.showFullScreen()
