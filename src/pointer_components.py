"""Animated interactive pointer arrow components for QGraphicsScene."""

from __future__ import annotations

import math
from typing import Callable, Optional

from PySide6.QtCore import QEasingCurve, QPointF, QRectF, Qt, QVariantAnimation
from PySide6.QtGui import QBrush, QColor, QPainter, QPainterPath, QPen, QPolygonF
from PySide6.QtWidgets import QGraphicsObject

from .resources import PALETTE


class AnimatedPointerItem(QGraphicsObject):
    """
    Draws an animated vector pointer arrow (straight or curved circular arc).
    Supports click-to-remove, green/coral validation glow, and smooth draw-in animation.
    """

    def __init__(
        self,
        pointer_id: str,
        kind: str,  # forward | backward | circular_next | circular_prev | head | null_next | null_prev
        start_pt: QPointF,
        end_pt: QPointF,
        color_hex: str = PALETTE["soft_teal"],
        curved: bool = False,
        curve_offset: float = 95.0,
        on_delete: Optional[Callable[["AnimatedPointerItem"], None]] = None,
    ) -> None:
        super().__init__()
        self.pointer_id = pointer_id
        self.kind = kind
        self._start = QPointF(start_pt)
        self._end = QPointF(end_pt)
        self._base_color = color_hex
        self._active_color = color_hex
        self._curved = curved
        self._curve_offset = curve_offset
        self._on_delete = on_delete
        self._progress: float = 1.0
        self.setZValue(-1)
        self.setAcceptHoverEvents(True)

        self._anim = QVariantAnimation(self)
        self._anim.setDuration(320)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._anim.valueChanged.connect(self._on_progress)

    def _on_progress(self, val) -> None:
        self._progress = float(val)
        self.update()

    def play_draw_animation(self) -> None:
        self._anim.stop()
        self._progress = 0.05
        self._anim.setStartValue(0.05)
        self._anim.setEndValue(1.0)
        self._anim.start()

    def set_endpoints(self, start_pt: QPointF, end_pt: QPointF) -> None:
        self.prepareGeometryChange()
        self._start = QPointF(start_pt)
        self._end = QPointF(end_pt)
        self.update()

    def set_status_color(self, status: str) -> None:
        if status == "success":
            self._active_color = PALETTE["soft_emerald"]
        elif status == "error":
            self._active_color = PALETTE["coral_error"]
        else:
            self._active_color = self._base_color
        self.update()

    def _build_path(self) -> QPainterPath:
        path = QPainterPath()
        path.moveTo(self._start)
        if not self._curved:
            cur_end = self._start + (self._end - self._start) * self._progress
            path.lineTo(cur_end)
        else:
            c1 = QPointF(self._start.x() + 28, self._start.y() + self._curve_offset)
            c2 = QPointF(self._end.x() - 28, self._end.y() + self._curve_offset)
            full = QPainterPath(self._start)
            full.cubicTo(c1, c2, self._end)
            steps = max(4, int(36 * self._progress))
            for i in range(1, steps + 1):
                t = (i / steps) * self._progress
                path.lineTo(full.pointAtPercent(t))
        return path

    def boundingRect(self) -> QRectF:
        return self._build_path().boundingRect().adjusted(-20, -20, 20, 20)

    def shape(self) -> QPainterPath:
        from PySide6.QtGui import QPainterPathStroker
        stroker = QPainterPathStroker()
        stroker.setWidth(14.0)
        return stroker.createStroke(self._build_path())

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.RightButton and self._on_delete:
            self._on_delete(self)
            event.accept()
            return
        super().mousePressEvent(event)

    def paint(self, painter: QPainter, option, widget=None) -> None:
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        path = self._build_path()
        col = QColor(self._active_color)
        pen = QPen(col, 3.4, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(path)

        # Draw crisp arrowhead at the tip
        if path.length() > 8.0:
            tip = path.pointAtPercent(1.0)
            prev = path.pointAtPercent(max(0.0, 1.0 - 10.0 / max(path.length(), 10.0)))
            angle = math.atan2(tip.y() - prev.y(), tip.x() - prev.x())
            size = 11.0
            p1 = tip - QPointF(math.cos(angle - math.pi / 6) * size, math.sin(angle - math.pi / 6) * size)
            p2 = tip - QPointF(math.cos(angle + math.pi / 6) * size, math.sin(angle + math.pi / 6) * size)
            painter.setBrush(QBrush(col))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawPolygon(QPolygonF([tip, p1, p2]))
