"""Interactive QGraphicsView / QGraphicsScene workspace with drag-and-drop, immediate type rejection,
animated snap-to-grid, pointer linking, and step-by-step traversal animations."""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple

from PySide6.QtCore import QEasingCurve, QPointF, QRectF, Qt, QTimer, QVariantAnimation, Signal
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import QGraphicsRectItem, QGraphicsScene, QGraphicsView, QLabel

from .game_modes import ChallengeSpec, GameMode, build_repair_model, build_valid_model
from .linked_list_engine import DoublyNode, LinkedListModel, LinkedListType
from .node_components import BaseNodeItem, DoublyNodeItem, MarkerItem, SinglyNodeItem
from .pointer_components import AnimatedPointerItem
from .resources import PALETTE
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
    PathValidationResult,
    validate_component_drop,
    validate_structure,
)


class WorkspaceView(QGraphicsView):
    """
    Central interactive Linked List construction arena.
    Synchronizes every placed node & pointer directly with `LinkedListModel`.
    """

    rejection_triggered = Signal(str, str)       # (badge, message)
    workspace_changed = Signal(int, int)         # (placed_nodes_count, required_nodes_count)
    connection_feedback = Signal(bool, str)      # (is_good, feedback_text)

    SLOT_Y = 230.0
    SLOT_START_X = 165.0
    SLOT_SPACING = 225.0

    def __init__(self, sound: SoundManager, parent=None) -> None:
        super().__init__(parent)
        self.sound = sound
        self.scene_obj = QGraphicsScene(0, 0, 1220, 620, self)
        self.setScene(self.scene_obj)
        self.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.SmoothPixmapTransform)
        self.setAcceptDrops(True)
        self.setStyleSheet(
            f"QGraphicsView {{ background: {PALETTE['soft_white']}; "
            f"border: 1.5px solid {PALETTE['border']}; border-radius: 16px; }}"
        )

        self.challenge: Optional[ChallengeSpec] = None
        self.model: Optional[LinkedListModel] = None
        self.active_tool: str = ARROW_FORWARD  # Active pointer tool for click-connecting nodes
        self._node_items: Dict[str, BaseNodeItem] = {}
        self._pointer_items: List[AnimatedPointerItem] = []
        self._slot_rects: List[QGraphicsRectItem] = []
        self._selected_src_id: Optional[str] = None
        self._node_counter: int = 0

        # Static workspace markers
        self._head_marker: Optional[MarkerItem] = None
        self._null_right_marker: Optional[MarkerItem] = None
        self._null_left_marker: Optional[MarkerItem] = None

        # Traversal animation state
        self._trav_timer = QTimer(self)
        self._trav_timer.timeout.connect(self._step_traversal_highlight)
        self._trav_sequence: List[str] = []
        self._trav_idx: int = 0

        # Floating rejection/info toast overlay
        self._toast = QLabel(self)
        self._toast.hide()
        self._toast.setWordWrap(True)
        self._toast.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._toast_timer = QTimer(self)
        self._toast_timer.setSingleShot(True)
        self._toast_timer.timeout.connect(self._toast.hide)

    def load_challenge(self, challenge: ChallengeSpec) -> None:
        self._trav_timer.stop()
        self.scene_obj.clear()
        self._node_items.clear()
        self._pointer_items.clear()
        self._slot_rects.clear()
        self._selected_src_id = None
        self._node_counter = 0

        self.challenge = challenge
        self.model = LinkedListModel(challenge.list_type)

        # Draw subtle dotted workspace grid & START/END slot guides
        n_slots = len(challenge.expected_values)
        self._draw_workspace_guides(n_slots, challenge.list_type)

        # Pre-populate for Repair Mode or Traversal Mode
        if challenge.mode == GameMode.REPAIR:
            pre = build_repair_model(challenge)
            self._hydrate_from_model(pre)
        elif challenge.mode == GameMode.TRAVERSAL:
            pre = build_valid_model(challenge)
            self._hydrate_from_model(pre)

        self._emit_progress()

    def _draw_workspace_guides(self, n_slots: int, list_type: LinkedListType) -> None:
        # Subtle slot placeholders
        for i in range(n_slots):
            sx = self.SLOT_START_X + i * self.SLOT_SPACING
            slot = QGraphicsRectItem(sx, self.SLOT_Y, 178, 80)
            slot.setPen(QPen(QColor("#BFD4EE"), 2.0, Qt.PenStyle.DashLine))
            slot.setBrush(QBrush(QColor(234, 242, 255, 110)))
            slot.setZValue(-10)
            self.scene_obj.addItem(slot)
            self._slot_rects.append(slot)

        # External HEAD marker above slot 0
        self._head_marker = MarkerItem("head", "HEAD", PALETTE["deep_navy"], PALETTE["pure_white"])
        self._head_marker.setPos(self.SLOT_START_X + 36, self.SLOT_Y - 110)
        self.scene_obj.addItem(self._head_marker)

        # Linear NULL markers for Singly / Doubly
        if list_type in (LinkedListType.SINGLY, LinkedListType.DOUBLY):
            end_x = self.SLOT_START_X + n_slots * self.SLOT_SPACING + 10
            self._null_right_marker = MarkerItem("null", "NULL", PALETTE["amber_bg"], PALETTE["warm_amber"], PALETTE["warm_amber"])
            self._null_right_marker.setPos(end_x, self.SLOT_Y + 18)
            self.scene_obj.addItem(self._null_right_marker)
        else:
            self._null_right_marker = None

        if list_type == LinkedListType.DOUBLY:
            self._null_left_marker = MarkerItem("null", "NULL", PALETTE["amber_bg"], PALETTE["warm_amber"], PALETTE["warm_amber"])
            self._null_left_marker.setPos(35, self.SLOT_Y + 18)
            self.scene_obj.addItem(self._null_left_marker)
        else:
            self._null_left_marker = None

    def _hydrate_from_model(self, src_model: LinkedListModel) -> None:
        """Render an existing LinkedListModel (for Repair or Traversal mode) onto the scene."""
        self.model = src_model
        for nid, node in src_model.nodes.items():
            slot_i = src_model.slot_order.get(nid, 0)
            kind = SINGLY_NODE if not isinstance(node, DoublyNode) else DOUBLY_NODE
            item = self._spawn_node_item(nid, node.data, kind, slot_i)
            item.play_place_animation()
        self.rebuild_pointer_graphics(animate=True)

    def _spawn_node_item(self, node_id: str, data: str, kind: str, slot_idx: int) -> BaseNodeItem:
        cls = SinglyNodeItem if kind == SINGLY_NODE else DoublyNodeItem
        item = cls(
            node_id=node_id,
            data=data,
            on_moved=self._on_node_moved,
            on_clicked=self._on_node_clicked,
            on_delete=self._on_node_delete,
        )
        sx = self.SLOT_START_X + slot_idx * self.SLOT_SPACING
        item.setPos(sx, self.SLOT_Y)
        item.slot_index = slot_idx
        self.scene_obj.addItem(item)
        self._node_items[node_id] = item
        return item

    def set_active_pointer_tool(self, tool_kind: str) -> bool:
        """Select a pointer tool from the toolbox with IMMEDIATE compatibility validation."""
        if self.challenge is None:
            return False
        res = validate_component_drop(self.challenge.list_type, tool_kind)
        if not res.allowed:
            self.sound.play("incorrect_placement")
            self._show_toast(res.badge, res.message, is_error=True)
            self.rejection_triggered.emit(res.badge, res.message)
            return False
        self.active_tool = tool_kind
        self._selected_src_id = None
        for item in self._node_items.values():
            item.set_highlight("normal")
        self._show_toast("Pointer Tool Active", f"Click a source node, then a target node to link ({tool_kind.replace('_', ' ').title()}).", is_error=False)
        return True

    # ---- Drag-and-Drop Handling with Immediate Validation & Bounce-Back ----
    def dragEnterEvent(self, event) -> None:
        if event.mimeData().hasText():
            event.acceptProposedAction()
        else:
            super().dragEnterEvent(event)

    def dragMoveEvent(self, event) -> None:
        if event.mimeData().hasText():
            event.acceptProposedAction()
        else:
            super().dragMoveEvent(event)

    def dropEvent(self, event) -> None:
        if not event.mimeData().hasText() or self.challenge is None or self.model is None:
            return
        payload = event.mimeData().text()
        parts = payload.split(":", 1)
        comp_kind = parts[0]
        comp_val = parts[1] if len(parts) > 1 else ""

        scene_pt = self.mapToScene(event.position().toPoint())
        # 1. IMMEDIATE COMPATIBILITY CHECK (Type Errors rejected before placement!)
        val_res = validate_component_drop(self.challenge.list_type, comp_kind)
        if not val_res.allowed:
            self.sound.play("incorrect_placement")
            self._animate_rejection_bounce(scene_pt, comp_val or comp_kind)
            self._show_toast(val_res.badge, val_res.message, is_error=True)
            self.rejection_triggered.emit(val_res.badge, val_res.message)
            event.acceptProposedAction()
            return

        # 2. Place valid component
        if comp_kind in (SINGLY_NODE, DOUBLY_NODE):
            slot_idx = self._nearest_free_slot(scene_pt)
            self._node_counter += 1
            nid = f"node_{self._node_counter}"
            self.model.add_node(nid, comp_val, comp_kind, slot_index=slot_idx)
            item = self._spawn_node_item(nid, comp_val, comp_kind, slot_idx)
            item.play_place_animation()
            self.sound.play("node_added")
            self._emit_progress()
        elif comp_kind == MARKER_HEAD:
            target = self._node_at_point(scene_pt)
            if target:
                self.model.set_head(target.node_id)
                self.rebuild_pointer_graphics(animate=True)
                self.sound.play("correct_connection")
                self.connection_feedback.emit(True, f"HEAD linked to node '{target.data}'.")
        elif comp_kind == MARKER_NULL:
            target = self._node_at_point(scene_pt)
            if target:
                # If dropped on left side of a DoublyNode, set Prev=NULL; else Next=NULL
                if isinstance(self.model.nodes[target.node_id], DoublyNode) and scene_pt.x() < target.scenePos().x() + target.WIDTH * 0.4:
                    self.model.connect_prev(target.node_id, None)
                    self.connection_feedback.emit(True, f"Set {target.data}.Prev = NULL.")
                else:
                    self.model.connect_next(target.node_id, None)
                    self.connection_feedback.emit(True, f"Set {target.data}.Next = NULL.")
                self.rebuild_pointer_graphics(animate=True)
                self.sound.play("correct_connection")
        elif comp_kind in (ARROW_FORWARD, ARROW_BACKWARD, ARROW_BIDIRECTIONAL, ARROW_CIRCULAR):
            self.set_active_pointer_tool(comp_kind)

        event.acceptProposedAction()

    def _animate_rejection_bounce(self, drop_pt: QPointF, label: str) -> None:
        """Flash coral highlight at drop point and animate ghost block bouncing back toward toolbox."""
        ghost = MarkerItem("reject", label[:8], PALETTE["coral_bg"], PALETTE["coral_error"], PALETTE["coral_error"])
        ghost.setPos(drop_pt - QPointF(46, 22))
        self.scene_obj.addItem(ghost)

        anim = QVariantAnimation(self)
        anim.setDuration(420)
        anim.setStartValue(ghost.pos())
        anim.setEndValue(QPointF(-100, drop_pt.y()))
        anim.setEasingCurve(QEasingCurve.Type.InBack)
        anim.valueChanged.connect(lambda p: ghost.setPos(p))
        anim.finished.connect(lambda: self.scene_obj.removeItem(ghost))
        anim.start()
        # Keep ref alive until finished
        self._last_bounce = anim

    def _show_toast(self, badge: str, message: str, is_error: bool = True) -> None:
        bg = PALETTE["coral_bg"] if is_error else PALETTE["emerald_bg"]
        brd = PALETTE["coral_error"] if is_error else PALETTE["soft_emerald"]
        badge_bg = PALETTE["coral_error"] if is_error else PALETTE["soft_emerald"]
        self._toast.setStyleSheet(
            f"QLabel {{ background: {bg}; border: 2px solid {brd}; border-radius: 12px; "
            f"padding: 10px 16px; color: {PALETTE['deep_navy']}; font-size: 13px; font-weight: 600; }}"
        )
        self._toast.setText(
            f"<span style='background:{badge_bg}; color:white; padding:2px 8px; border-radius:6px;'>{badge}</span>"
            f"&nbsp;&nbsp;{message}"
        )
        self._toast.adjustSize()
        w = min(max(360, self._toast.width() + 24), self.width() - 40)
        self._toast.setFixedWidth(w)
        self._toast.adjustSize()
        self._toast.move((self.width() - self._toast.width()) // 2, 16)
        self._toast.show()
        self._toast.raise_()
        self._toast_timer.start(4000)

    def _nearest_free_slot(self, pt: QPointF) -> int:
        used = {item.slot_index for item in self._node_items.values()}
        n_slots = max(len(self._slot_rects), 5)
        best_idx = 0
        best_dist = 1e9
        for i in range(n_slots):
            if i in used:
                continue
            sx = self.SLOT_START_X + i * self.SLOT_SPACING + 80
            d = abs(pt.x() - sx)
            if d < best_dist:
                best_dist = d
                best_idx = i
        return best_idx

    def _node_at_point(self, pt: QPointF) -> Optional[BaseNodeItem]:
        for item in self._node_items.values():
            if item.sceneBoundingRect().adjusted(-20, -20, 20, 20).contains(pt):
                return item
        return None

    def _on_node_moved(self, item: BaseNodeItem) -> None:
        # Snap slot index based on horizontal order & update pointer endpoints smoothly
        if self.model is not None:
            idx = max(0, round((item.scenePos().x() - self.SLOT_START_X) / self.SLOT_SPACING))
            item.slot_index = idx
            self.model.slot_order[item.node_id] = idx
        self.rebuild_pointer_graphics(animate=False)

    def _on_node_delete(self, item: BaseNodeItem) -> None:
        if self.model is None:
            return
        self.model.remove_node(item.node_id)
        self.scene_obj.removeItem(item)
        self._node_items.pop(item.node_id, None)
        if self._selected_src_id == item.node_id:
            self._selected_src_id = None
        self.rebuild_pointer_graphics(animate=False)
        self._emit_progress()

    def _on_node_clicked(self, item: BaseNodeItem) -> None:
        """Two-click node connection using the currently selected pointer tool."""
        if self.model is None or self.challenge is None:
            return
        if self._selected_src_id is None:
            self._selected_src_id = item.node_id
            item.set_highlight("selected")
            return

        src_id = self._selected_src_id
        dst_id = item.node_id
        self._selected_src_id = None
        if src_id in self._node_items:
            self._node_items[src_id].set_highlight("normal")

        if src_id == dst_id:
            return

        tool = self.active_tool
        try:
            if tool == ARROW_FORWARD:
                self.model.connect_next(src_id, dst_id)
            elif tool == ARROW_BACKWARD:
                self.model.connect_prev(src_id, dst_id)
            elif tool == ARROW_BIDIRECTIONAL:
                self.model.connect_bidirectional(src_id, dst_id)
            elif tool == ARROW_CIRCULAR:
                self.model.connect_next(src_id, dst_id)
                if self.challenge.list_type == LinkedListType.CIRCULAR_DOUBLY:
                    self.model.connect_prev(dst_id, src_id)
            self.sound.play("correct_connection")
            self.rebuild_pointer_graphics(animate=True)
            self.connection_feedback.emit(True, f"Connected {self.model.nodes[src_id].data} → {self.model.nodes[dst_id].data}.")
        except TypeError as exc:
            self.sound.play("incorrect_placement")
            self._show_toast("Incorrect Component", str(exc), is_error=True)

    def rebuild_pointer_graphics(self, animate: bool = False) -> None:
        """Synchronize visual AnimatedPointerItem shapes 1-to-1 with real model references."""
        for p in self._pointer_items:
            self.scene_obj.removeItem(p)
        self._pointer_items.clear()
        if self.model is None:
            return

        # 1. HEAD arrow
        if self.model.head is not None and self._head_marker is not None:
            h_item = self._node_items.get(self.model.head.node_id)
            if h_item:
                arrow = AnimatedPointerItem(
                    "head_ptr", "head",
                    self._head_marker.bottom_port(), h_item.top_port(),
                    color_hex=PALETTE["deep_navy"],
                )
                self.scene_obj.addItem(arrow)
                if animate:
                    arrow.play_draw_animation()
                self._pointer_items.append(arrow)

        # 2. Real `.next` and `.prev` node references
        for nid, node in self.model.nodes.items():
            src_item = self._node_items.get(nid)
            if not src_item:
                continue

            # Forward / Circular Next
            if node.next is not None and node.next.node_id in self._node_items:
                dst_item = self._node_items[node.next.node_id]
                is_loop = dst_item.scenePos().x() < src_item.scenePos().x()
                if is_loop:
                    arrow = AnimatedPointerItem(
                        f"next_{nid}", "circular_next",
                        src_item.bottom_port() + QPointF(16, 0),
                        dst_item.bottom_port() - QPointF(16, 0),
                        color_hex=PALETTE["soft_emerald"],
                        curved=True,
                        curve_offset=110.0,
                        on_delete=lambda p, s=nid: self._remove_next_ptr(s),
                    )
                else:
                    y_off = -12.0 if isinstance(node, DoublyNode) else 0.0
                    arrow = AnimatedPointerItem(
                        f"next_{nid}", "forward",
                        src_item.right_port() + QPointF(0, y_off),
                        dst_item.left_port() + QPointF(0, y_off),
                        color_hex=PALETTE["royal_blue"],
                        on_delete=lambda p, s=nid: self._remove_next_ptr(s),
                    )
                self.scene_obj.addItem(arrow)
                if animate:
                    arrow.play_draw_animation()
                self._pointer_items.append(arrow)
            elif nid in self.model.null_next_marked and self._null_right_marker is not None:
                arrow = AnimatedPointerItem(
                    f"null_next_{nid}", "null_next",
                    src_item.right_port(), self._null_right_marker.left_port(),
                    color_hex=PALETTE["warm_amber"],
                    on_delete=lambda p, s=nid: self._remove_next_ptr(s),
                )
                self.scene_obj.addItem(arrow)
                self._pointer_items.append(arrow)

            # Backward / Circular Prev (DoublyNode)
            if isinstance(node, DoublyNode):
                if node.prev is not None and node.prev.node_id in self._node_items:
                    dst_item = self._node_items[node.prev.node_id]
                    is_loop = dst_item.scenePos().x() > src_item.scenePos().x()
                    if is_loop:
                        arrow = AnimatedPointerItem(
                            f"prev_{nid}", "circular_prev",
                            src_item.bottom_port() - QPointF(16, 0),
                            dst_item.bottom_port() + QPointF(16, 0),
                            color_hex=PALETTE["muted_lavender"],
                            curved=True,
                            curve_offset=155.0,
                            on_delete=lambda p, s=nid: self._remove_prev_ptr(s),
                        )
                    else:
                        arrow = AnimatedPointerItem(
                            f"prev_{nid}", "backward",
                            src_item.left_port() + QPointF(0, 12.0),
                            dst_item.right_port() + QPointF(0, 12.0),
                            color_hex=PALETTE["soft_teal"],
                            on_delete=lambda p, s=nid: self._remove_prev_ptr(s),
                        )
                    self.scene_obj.addItem(arrow)
                    if animate:
                        arrow.play_draw_animation()
                    self._pointer_items.append(arrow)
                elif nid in self.model.null_prev_marked and self._null_left_marker is not None:
                    arrow = AnimatedPointerItem(
                        f"null_prev_{nid}", "null_prev",
                        src_item.left_port(), self._null_left_marker.right_port(),
                        color_hex=PALETTE["warm_amber"],
                        on_delete=lambda p, s=nid: self._remove_prev_ptr(s),
                    )
                    self.scene_obj.addItem(arrow)
                    self._pointer_items.append(arrow)

    def _remove_next_ptr(self, src_id: str) -> None:
        if self.model:
            self.model.disconnect_next(src_id)
            self.rebuild_pointer_graphics(animate=False)

    def _remove_prev_ptr(self, src_id: str) -> None:
        if self.model:
            self.model.disconnect_prev(src_id)
            self.rebuild_pointer_graphics(animate=False)

    def check_path(self) -> PathValidationResult:
        """Run full structural validation on the real LinkedListModel and animate feedback."""
        assert self.model is not None and self.challenge is not None
        res = validate_structure(self.model, self.challenge.expected_values)
        status = "success" if res.is_valid else "error"
        for p in self._pointer_items:
            p.set_status_color(status)
        if res.is_valid:
            self.sound.play("level_completed")
            self.play_traversal_animation(direction="both" if self.challenge.list_type in (LinkedListType.DOUBLY, LinkedListType.CIRCULAR_DOUBLY) else "forward")
        else:
            self.sound.play("incorrect_placement")
            self._show_toast("Path Check", res.errors[0] if res.errors else res.summary, is_error=True)
        return res

    def play_traversal_animation(self, direction: str = "forward") -> None:
        """Animate glowing node highlights along real `.next` and/or `.prev` references."""
        if self.model is None:
            return
        self._trav_timer.stop()
        fwd, is_circ = self.model.traverse_forward()
        seq = [n.node_id for n in fwd]
        if is_circ and seq:
            seq.append(seq[0])
        if direction in ("backward", "both") and self.model.list_type in (LinkedListType.DOUBLY, LinkedListType.CIRCULAR_DOUBLY):
            bwd, _ = self.model.traverse_backward()
            bwd_ids = [n.node_id for n in bwd]
            seq = bwd_ids if direction == "backward" else (seq + bwd_ids)
        self._trav_sequence = seq
        self._trav_idx = 0
        if seq:
            self._trav_timer.start(480)

    def _step_traversal_highlight(self) -> None:
        for item in self._node_items.values():
            item.set_highlight("normal")
        if self._trav_idx >= len(self._trav_sequence):
            self._trav_timer.stop()
            return
        nid = self._trav_sequence[self._trav_idx]
        if nid in self._node_items:
            self._node_items[nid].set_highlight("active")
        self._trav_idx += 1

    def _emit_progress(self) -> None:
        if self.challenge and self.model:
            self.workspace_changed.emit(len(self.model.nodes), len(self.challenge.expected_values))
