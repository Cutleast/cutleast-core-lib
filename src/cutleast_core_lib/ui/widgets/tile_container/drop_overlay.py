"""
Copyright (c) Cutleast
"""

from collections.abc import Callable
from typing import Optional, override

from cutleast_core_lib.ui.theme.manager import ThemeManager
from cutleast_core_lib.ui.theme.models.theme import Theme
from cutleast_core_lib.ui.theme.utils import qss_size_to_pixels
from PySide6.QtCore import (
    QEasingCurve,
    QEvent,
    QObject,
    QPoint,
    QRect,
    QRectF,
    Qt,
    QVariantAnimation,
    Signal,
)
from PySide6.QtGui import (
    QColor,
    QDragEnterEvent,
    QDragLeaveEvent,
    QDragMoveEvent,
    QDropEvent,
    QPainter,
    QPaintEvent,
    QPen,
)
from PySide6.QtWidgets import QWidget

MIME_TYPE: str = "application/x-tile-container-widget"


class DropOverlay(QWidget):
    """
    Captures internal drags above content widgets and paints the drop preview.
    """

    hover_changed = Signal(QPoint)
    """
    Reports the pointer position during a drag.

    Args:
        QPoint: Position in workspace coordinates.
    """

    drop_requested = Signal(QPoint)
    """
    Reports a completed drop.

    Args:
        QPoint: Position in workspace coordinates.
    """

    __token: bytes
    __target: Optional[QRect]
    __rectangle: QRectF
    __start_rectangle: QRectF
    __end_rectangle: QRectF
    __opacity: float
    __start_opacity: float
    __end_opacity: float
    __label: str
    __animation: QVariantAnimation
    __source: Optional[QObject]
    __target_at: Callable[[QPoint], Optional[QWidget]]
    __event_target: Optional[QWidget]

    @override
    def __init__(
        self,
        token: bytes,
        parent: QWidget,
        *,
        target_at: Callable[[QPoint], Optional[QWidget]],
    ) -> None:
        """
        Args:
            token (bytes): Container-specific drag token.
            parent (QWidget): Owning workspace.
            target_at (Callable[[QPoint], Optional[QWidget]]): Resolves native targets
                from pointer positions relative to this surface.
        """

        super().__init__(parent)

        self.__target_at = target_at
        self.__event_target = None
        self.__token = token
        self.__target = None
        self.__rectangle = QRectF()
        self.__start_rectangle = QRectF()
        self.__end_rectangle = QRectF()
        self.__opacity = 0
        self.__start_opacity = 0
        self.__end_opacity = 0
        self.__label = ""
        self.__animation = QVariantAnimation(self)
        self.__animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.__animation.setDuration(140)

        self.__init_ui()

        self.__source = None

        self.__animation.valueChanged.connect(self.__on_animation_value_changed)
        ThemeManager.get().theme_changed.connect(self.__on_theme_changed)

    def __init_ui(self) -> None:
        self.setAcceptDrops(True)
        self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground)
        self.update()
        self.hide()

    def __on_theme_changed(self, theme: Theme) -> None:
        self.update()

    def setDragSource(self, source: QObject) -> None:
        """
        Accepts only events from the active, authenticated native drag source.

        Args:
            source (QObject): Source bar of the current internal drag.
        """

        self.__source = source

    def setPreview(self, rectangle: Optional[QRect], label: str = "") -> None:
        """
        Updates the logical drop zone immediately and animates only its appearance.

        Args:
            rectangle (Optional[QRect]): Zone to paint, or None to clear the preview.
            label (str): Translated action description.
        """

        if rectangle == self.__target and (rectangle is None or label == self.__label):
            return

        self.__target = None if rectangle is None else QRect(rectangle)
        if rectangle is None:
            self.__animate(self.__rectangle, 0)
            return

        if self.__opacity == 0:
            self.__rectangle = QRectF(rectangle)
            self.__opacity = 0

        self.__label = label
        self.__animate(QRectF(rectangle), 1)

    def reset(self) -> None:
        """
        Immediately clears transient visuals when a drag begins or ends.
        """

        self.__animation.stop()
        self.__leave_event_target()
        self.__source = None
        self.__target = None
        self.__rectangle = QRectF()
        self.__opacity = 0
        self.__label = ""
        self.update()

    def __animate(self, rectangle: QRectF, opacity: float) -> None:
        """
        Retargets a transition from its currently visible geometry and opacity.

        Args:
            rectangle (QRectF): Destination geometry.
            opacity (float): Destination opacity.
        """

        self.__animation.stop()
        self.__start_rectangle = QRectF(self.__rectangle)
        self.__end_rectangle = QRectF(rectangle)
        self.__start_opacity = self.__opacity
        self.__end_opacity = opacity
        self.__animation.setStartValue(0.0)
        self.__animation.setEndValue(1.0)
        self.__animation.start()

    def __on_animation_value_changed(self, progress: float) -> None:
        """
        Interpolates painted properties without affecting drop hit testing.

        Args:
            progress (float): Eased transition progress from zero to one.
        """

        start: QRectF = self.__start_rectangle
        end: QRectF = self.__end_rectangle
        self.__rectangle = QRectF(
            start.topLeft() + (end.topLeft() - start.topLeft()) * progress,
            start.size() + (end.size() - start.size()) * progress,
        )
        self.__opacity = (
            self.__start_opacity + (self.__end_opacity - self.__start_opacity) * progress
        )
        self.update()

    def acceptsDrag(self, event: QDropEvent) -> bool:
        """
        Checks that a drag originated from this workspace.

        Args:
            event (QDropEvent): Drag or drop event.

        Returns:
            bool: Whether the event belongs to the active internal drag.
        """

        return (
            self.__source is not None
            and event.source() is self.__source
            and event.mimeData().data(MIME_TYPE).data() == self.__token
        )

    def __leave_event_target(self) -> None:
        """
        Sends one native leave event before forgetting the previous forwarded target.
        """

        target: Optional[QWidget] = self.__event_target
        self.__event_target = None
        if target is not None:
            target.event(QDragLeaveEvent())

    def __route_event(self, event: QDropEvent) -> bool:
        """
        Forwards authenticated events to a native target without managing its visuals.

        Args:
            event (QDropEvent): Drag event positioned relative to this surface.

        Returns:
            bool: Whether the event belongs to a forwarded target rather than the pane.
        """

        target: Optional[QWidget] = self.__target_at(event.position().toPoint())
        if target is not self.__event_target:
            self.__leave_event_target()

        if target is None:
            return False

        self.setPreview(None)
        position = QPoint(
            target.mapFromGlobal(self.mapToGlobal(event.position().toPoint()))
        )
        if self.__event_target is None:
            enter = QDragEnterEvent(
                position,
                event.possibleActions(),
                event.mimeData(),
                event.buttons(),
                event.modifiers(),
            )
            # QApplication would route synthetic drag events back to this surface.
            target.event(enter)
            if not enter.isAccepted():
                event.ignore()
                return True

            self.__event_target = target

        forwarded: QDropEvent
        if event.type() == QEvent.Type.Drop:
            forwarded = QDropEvent(
                position,
                event.possibleActions(),
                event.mimeData(),
                event.buttons(),
                event.modifiers(),
            )
        else:
            forwarded = QDragMoveEvent(
                position,
                event.possibleActions(),
                event.mimeData(),
                event.buttons(),
                event.modifiers(),
            )

        target.event(forwarded)
        event.setDropAction(forwarded.dropAction())
        event.setAccepted(forwarded.isAccepted())
        return True

    @override
    def dragEnterEvent(self, event: QDragEnterEvent) -> None:
        self.dragMoveEvent(event)

    @override
    def dragMoveEvent(self, event: QDragMoveEvent) -> None:
        if self.acceptsDrag(event):
            if self.__route_event(event):
                return

            event.setDropAction(Qt.DropAction.MoveAction)
            event.accept()
            self.hover_changed.emit(event.position().toPoint())
        else:
            event.ignore()

    @override
    def dragLeaveEvent(self, event: QDragLeaveEvent) -> None:
        self.__leave_event_target()
        self.setPreview(None)
        event.accept()

    @override
    def dropEvent(self, event: QDropEvent) -> None:
        if self.acceptsDrag(event):
            if self.__route_event(event):
                return

            if self.__target is not None:
                self.drop_requested.emit(event.position().toPoint())
                event.setDropAction(Qt.DropAction.MoveAction)
                event.accept()
                return

        event.ignore()

    @override
    def paintEvent(self, event: QPaintEvent) -> None:
        if self.__opacity <= 0:
            return

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setOpacity(self.__opacity)
        self.__paint_panel_preview(painter)
        painter.end()

    def __paint_panel_preview(self, painter: QPainter) -> None:
        """
        Paints a rounded panel highlight using the shared theme's palette and metrics.

        Args:
            painter (QPainter): Painter with the animated opacity already applied.
        """

        theme: Theme = ThemeManager.get().theme

        fill = QColor(theme.resolve(theme.colors.primary_bg_hover))
        fill.setAlphaF(fill.alphaF() * 0.5)
        width: float = max(0, qss_size_to_pixels(theme.metrics.border_width_focus, self))
        radius: float = max(0, qss_size_to_pixels(theme.metrics.radius_l, self))
        border = QPen(QColor(theme.resolve(theme.colors.primary_bg_hover)), width)
        if width == 0:
            border.setStyle(Qt.PenStyle.NoPen)

        painter.setPen(border)
        painter.setBrush(fill)
        inset: float = width / 2
        painter.drawRoundedRect(
            self.__rectangle.adjusted(inset, inset, -inset, -inset), radius, radius
        )
        painter.setPen(QColor(theme.resolve(theme.colors.primary_fg)))
        painter.setFont(theme.texts.emphasized.as_qfont())
        painter.drawText(self.__rectangle, Qt.AlignmentFlag.AlignCenter, self.__label)
