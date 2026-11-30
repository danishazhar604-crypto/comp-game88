"""Interactive editable vector QGraphicsItem components for Linked List nodes and markers."""

from __future__ import annotations

from typing import Callable, Optional

from PySide6.QtCore import QPointF, QRectF, Qt, QVariantAnimation, QEasingCurve
from PySide6.QtGui import QBrush, QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QGraphicsDropShadowEffect, QGraphicsItem, QGraphicsObject

from .resources import PALETTE


class BaseNodeItem(QGraphicsObject):
    """Base draggable, snap-to-grid editable vector node with placement & traversal animations."""

    WIDTH = 152.0
    HEIGHT = 76.0

    def __init__(
        self,
        node_id: str,
        data: str,
        node_kind: str,
        on_moved: Optional[Callable[["BaseNodeItem"], None]] = None,
        on_clicked: Optional[Callable[["BaseNodeItem"], None]] = None,
        on_delete: Optional[Callable[["BaseNodeItem"], None]] = None,
    ) -> None:
        super().__init__()
        self.node_id = node_id
        self.data = data
        self.node_kind = node_kind
        self.slot_index: int = -1
        self._on_moved = on_moved
        self._on_clicked = on_clicked
        self._on_delete = on_delete
        self._highlight_state: str = "normal"  # normal | active | success | error | selected
        self._hovered: bool = False

        self.setFlags(
            QGraphicsItem.GraphicsItemFlag.ItemIsMovable
            | QGraphicsItem.GraphicsItemFlag.ItemIsSelectable
            | QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges
        )
        self.setAcceptHoverEvents(True)
        self.setTransformOriginPoint(self.WIDTH / 2.0, self.HEIGHT / 2.0)

        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(18)
        shadow.setOffset(0, 5)
        shadow.setColor(QColor(23, 50, 77, 36))
        self.setGraphicsEffect(shadow)

        self._scale_anim = QVariantAnimation(self)
        self._scale_anim.setDuration(240)
        self._scale_anim.setEasingCurve(QEasingCurve.Type.OutBack)
        self._scale_anim.valueChanged.connect(lambda v: self.setScale(float(v)))

    def play_place_animation(self) -> None:
        self._scale_anim.stop()
        self._scale_anim.setStartValue(0.75)
        self._scale_anim.setEndValue(1.0)
        self._scale_anim.start()

    def set_highlight(self, state: str) -> None:
        self._highlight_state = state
        self.update()

    def boundingRect(self) -> QRectF:
        return QRectF(-4, -4, self.WIDTH + 8, self.HEIGHT + 8)

    def left_port(self) -> QPointF:
        return self.scenePos() + QPointF(0, self.HEIGHT / 2.0)

    def right_port(self) -> QPointF:
        return self.scenePos() + QPointF(self.WIDTH, self.HEIGHT / 2.0)

    def top_port(self) -> QPointF:
        return self.scenePos() + QPointF(self.WIDTH / 2.0, 0)

    def bottom_port(self) -> QPointF:
        return self.scenePos() + QPointF(self.WIDTH / 2.0, self.HEIGHT)

    def hoverEnterEvent(self, event) -> None:
        self._hovered = True
        self.update()
        super().hoverEnterEvent(event)

    def hoverLeaveEvent(self, event) -> None:
        self._hovered = False
        self.update()
        super().hoverLeaveEvent(event)

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.RightButton and self._on_delete:
            self._on_delete(self)
            event.accept()
            return
        if event.button() == Qt.MouseButton.LeftButton and self._on_clicked:
            self._on_clicked(self)
        super().mousePressEvent(event)

    def itemChange(self, change, value):
        if change == QGraphicsItem.GraphicsItemChange.ItemPositionHasChanged and self._on_moved:
            self._on_moved(self)
        return super().itemChange(change, value)

    def _border_color(self, default_hex: str) -> QColor:
        if self._highlight_state == "success":
            return QColor(PALETTE["soft_emerald"])
        if self._highlight_state == "error":
            return QColor(PALETTE["coral_error"])
        if self._highlight_state in ("active", "selected") or self._hovered:
            return QColor(PALETTE["royal_blue"])
        return QColor(default_hex)


class SinglyNodeItem(BaseNodeItem):
    """Editable 2-compartment Singly Node: [ Data | Next ]."""

    WIDTH = 148.0
    HEIGHT = 76.0

    def __init__(self, node_id: str, data: str, **kwargs) -> None:
        super().__init__(node_id, data, "singly_node", **kwargs)

    def paint(self, painter: QPainter, option, widget=None) -> None:
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = QRectF(0, 0, self.WIDTH, self.HEIGHT)
        split_x = self.WIDTH * 0.56

        # Outer rounded path
        path = QPainterPath()
        path.addRoundedRect(rect, 12, 12)
        painter.save()
        painter.setClipPath(path)

        # Left compartment: Data (Royal Blue gradient)
        g_left = QLinearGradient(0, 0, split_x, self.HEIGHT)
        if self._highlight_state == "active":
            g_left.setColorAt(0, QColor(PALETTE["soft_emerald"]))
            g_left.setColorAt(1, QColor("#3E8E6E"))
        else:
            g_left.setColorAt(0, QColor(PALETTE["royal_blue"]))
            g_left.setColorAt(1, QColor("#3B6BC8"))
        painter.fillRect(QRectF(0, 0, split_x, self.HEIGHT), QBrush(g_left))

        # Right compartment: Next (Pale Teal)
        painter.fillRect(QRectF(split_x, 0, self.WIDTH - split_x, self.HEIGHT), QColor(PALETTE["pale_teal"]))

        # Divider line
        painter.setPen(QPen(QColor(PALETTE["soft_teal"]), 1.5))
        painter.drawLine(QPointF(split_x, 0), QPointF(split_x, self.HEIGHT))
        painter.restore()

        # Border
        pen_w = 3.0 if self._highlight_state != "normal" or self._hovered else 1.8
        painter.setPen(QPen(self._border_color(PALETTE["royal_blue"]), pen_w))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRoundedRect(rect, 12, 12)

        # Labels
        painter.setPen(QColor(PALETTE["pure_white"]))
        painter.setFont(QFont("Segoe UI", 20, QFont.Weight.Bold))
        painter.drawText(QRectF(0, 2, split_x, self.HEIGHT - 20), Qt.AlignmentFlag.AlignCenter, self.data)
        painter.setFont(QFont("Segoe UI", 9, QFont.Weight.DemiBold))
        painter.drawText(QRectF(0, self.HEIGHT - 22, split_x, 18), Qt.AlignmentFlag.AlignCenter, "DATA")

        painter.setPen(QColor(PALETTE["deep_navy"]))
        painter.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        painter.drawText(QRectF(split_x, 0, self.WIDTH - split_x, self.HEIGHT), Qt.AlignmentFlag.AlignCenter, "Next")


class DoublyNodeItem(BaseNodeItem):
    """Editable 3-compartment Doubly Node: [ Prev | Data | Next ]."""

    WIDTH = 176.0
    HEIGHT = 76.0

    def __init__(self, node_id: str, data: str, **kwargs) -> None:
        super().__init__(node_id, data, "doubly_node", **kwargs)

    def paint(self, painter: QPainter, option, widget=None) -> None:
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = QRectF(0, 0, self.WIDTH, self.HEIGHT)
        x1 = self.WIDTH * 0.28
        x2 = self.WIDTH * 0.72

        path = QPainterPath()
        path.addRoundedRect(rect, 12, 12)
        painter.save()
        painter.setClipPath(path)

        # Prev compartment
        painter.fillRect(QRectF(0, 0, x1, self.HEIGHT), QColor(PALETTE["pale_teal"]))

        # Data compartment
        g_mid = QLinearGradient(x1, 0, x2, self.HEIGHT)
        if self._highlight_state == "active":
            g_mid.setColorAt(0, QColor(PALETTE["soft_emerald"]))
            g_mid.setColorAt(1, QColor("#3E8E6E"))
        else:
            g_mid.setColorAt(0, QColor(PALETTE["royal_blue"]))
            g_mid.setColorAt(1, QColor(PALETTE["muted_lavender"]))
        painter.fillRect(QRectF(x1, 0, x2 - x1, self.HEIGHT), QBrush(g_mid))

        # Next compartment
        painter.fillRect(QRectF(x2, 0, self.WIDTH - x2, self.HEIGHT), QColor(PALETTE["pale_teal"]))

        painter.setPen(QPen(QColor(PALETTE["soft_teal"]), 1.5))
        painter.drawLine(QPointF(x1, 0), QPointF(x1, self.HEIGHT))
        painter.drawLine(QPointF(x2, 0), QPointF(x2, self.HEIGHT))
        painter.restore()

        pen_w = 3.0 if self._highlight_state != "normal" or self._hovered else 1.8
        painter.setPen(QPen(self._border_color(PALETTE["soft_teal"]), pen_w))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRoundedRect(rect, 12, 12)

        painter.setPen(QColor(PALETTE["deep_navy"]))
        painter.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        painter.drawText(QRectF(0, 0, x1, self.HEIGHT), Qt.AlignmentFlag.AlignCenter, "Prev")
        painter.drawText(QRectF(x2, 0, self.WIDTH - x2, self.HEIGHT), Qt.AlignmentFlag.AlignCenter, "Next")

        painter.setPen(QColor(PALETTE["pure_white"]))
        painter.setFont(QFont("Segoe UI", 20, QFont.Weight.Bold))
        painter.drawText(QRectF(x1, 2, x2 - x1, self.HEIGHT - 20), Qt.AlignmentFlag.AlignCenter, self.data)
        painter.setFont(QFont("Segoe UI", 9, QFont.Weight.DemiBold))
        painter.drawText(QRectF(x1, self.HEIGHT - 22, x2 - x1, 18), Qt.AlignmentFlag.AlignCenter, "DATA")


class MarkerItem(QGraphicsObject):
    """Special workspace markers: HEAD, NULL, START, END."""

    def __init__(self, marker_kind: str, label: str, fill_hex: str, text_hex: str = "#FFFFFF", border_hex: str = "") -> None:
        super().__init__()
        self.marker_kind = marker_kind
        self.label = label
        self.fill_hex = fill_hex
        self.text_hex = text_hex
        self.border_hex = border_hex or fill_hex
        self.width = 92.0
        self.height = 44.0

    def boundingRect(self) -> QRectF:
        return QRectF(-2, -2, self.width + 4, self.height + 4)

    def center_port(self) -> QPointF:
        return self.scenePos() + QPointF(self.width / 2.0, self.height / 2.0)

    def bottom_port(self) -> QPointF:
        return self.scenePos() + QPointF(self.width / 2.0, self.height)

    def left_port(self) -> QPointF:
        return self.scenePos() + QPointF(0, self.height / 2.0)

    def right_port(self) -> QPointF:
        return self.scenePos() + QPointF(self.width, self.height / 2.0)

    def paint(self, painter: QPainter, option, widget=None) -> None:
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(0, 0, self.width, self.height)
        painter.setBrush(QColor(self.fill_hex))
        painter.setPen(QPen(QColor(self.border_hex), 2.0))
        painter.drawRoundedRect(r, 20, 20)
        painter.setPen(QColor(self.text_hex))
        painter.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        painter.drawText(r, Qt.AlignmentFlag.AlignCenter, self.label)
