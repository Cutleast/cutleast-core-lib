"""
Copyright (c) Cutleast
"""

from __future__ import annotations

from typing import Optional, override

from PySide6.QtCore import QPoint, QRect, QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QIcon, QMouseEvent, QPainter, QPaintEvent, QPen
from PySide6.QtWidgets import QWidget

from ..theme.manager import ThemeManager
from ..theme.models.theme import Theme
from .smooth_scroll_area import SmoothScrollArea


class TimelineView(SmoothScrollArea):
    """
    Timeline of layers over frames, like the timeline of animation tools: a ruler
    with frame numbers, one row per layer with its spans (a dot marks the first
    frame of each span) and markers (e.g. frame scripts), and a playhead at the
    current frame. Clicking selects a frame and a layer; dragging with the left mouse
    button moves the playhead.
    """

    class Layer:
        """
        Row of the timeline.
        """

        name: str
        """Name shown in the layer column."""

        icon: Optional[QIcon]
        """Icon shown before the name."""

        spans: list[tuple[int, int]]
        """Frame ranges (first and last frame, both included) the layer is shown."""

        markers: list[int]
        """Frames with a marker, e.g. a frame script."""

        def __init__(
            self,
            name: str,
            icon: Optional[QIcon] = None,
            spans: Optional[list[tuple[int, int]]] = None,
            markers: Optional[list[int]] = None,
        ) -> None:
            """
            Args:
                name (str): Name shown in the layer column.
                icon (Optional[QIcon], optional): Icon before the name. Defaults to
                    None.
                spans (Optional[list[tuple[int, int]]], optional): Frame ranges.
                    Defaults to None.
                markers (Optional[list[int]], optional): Frames with a marker.
                    Defaults to None.
            """

            self.name = name
            self.icon = icon
            self.spans = spans or []
            self.markers = markers or []

    class _Canvas(QWidget):
        """
        Paints the timeline.
        """

        NAME_WIDTH: int = 170
        """Width of the layer column."""

        HEADER_HEIGHT: int = 24
        """Height of the ruler."""

        ROW_HEIGHT: int = 22
        """Height of a layer row."""

        FRAME_WIDTH: int = 16
        """Width of a frame."""

        view: TimelineView
        """The owning view."""

        dragging: bool
        """Whether the user is dragging the playhead."""

        def __init__(self, view: TimelineView) -> None:
            """
            Args:
                view (TimelineView): The owning view.
            """

            super().__init__()

            self.view = view
            self.dragging = False

        @override
        def sizeHint(self) -> QSize:
            return QSize(
                self.NAME_WIDTH + (self.view.frameCount() + 2) * self.FRAME_WIDTH,
                self.HEADER_HEIGHT + len(self.view.layers()) * self.ROW_HEIGHT + 4,
            )

        def frame_at(self, x: int) -> int:
            """
            Args:
                x (int): Horizontal position.

            Returns:
                int: Index of the frame at the position, or -1.
            """

            if x < self.NAME_WIDTH:
                return -1

            frame: int = (x - self.NAME_WIDTH) // self.FRAME_WIDTH

            return frame if frame < self.view.frameCount() else -1

        def frame_x(self, frame: int) -> int:
            """
            Args:
                frame (int): Index of a frame.

            Returns:
                int: Left edge of the frame.
            """

            return self.NAME_WIDTH + frame * self.FRAME_WIDTH

        @override
        def mousePressEvent(self, event: QMouseEvent) -> None:
            position: QPoint = event.position().toPoint()
            frame: int = self.frame_at(position.x())
            row: int = (position.y() - self.HEADER_HEIGHT) // self.ROW_HEIGHT
            if position.y() >= self.HEADER_HEIGHT and row < len(self.view.layers()):
                self.view.setCurrentLayer(row)
                self.view.layerClicked.emit(row)
            if frame >= 0:
                self.view.setCurrentFrame(frame)
                self.view.frameClicked.emit(frame)
                self.dragging = event.button() == Qt.MouseButton.LeftButton

        @override
        def mouseMoveEvent(self, event: QMouseEvent) -> None:
            if not self.dragging or self.view.frameCount() == 0:
                return

            x: int = max(event.position().toPoint().x(), self.NAME_WIDTH)
            frame: int = min(
                (x - self.NAME_WIDTH) // self.FRAME_WIDTH, self.view.frameCount() - 1
            )
            if frame != self.view.currentFrame():
                self.view.setCurrentFrame(frame)
                self.view.frameClicked.emit(frame)

        @override
        def mouseReleaseEvent(self, event: QMouseEvent) -> None:
            if event.button() == Qt.MouseButton.LeftButton:
                self.dragging = False

        @override
        def paintEvent(self, event: QPaintEvent) -> None:
            theme = ThemeManager.get().theme
            colors = theme.colors

            def color(token: str) -> QColor:
                return QColor(theme.resolve(token))

            painter = QPainter(self)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            primary: QColor = color(colors.primary_fg)
            text: QColor = color(theme.texts.text.color)
            secondary: QColor = color(theme.texts.secondary.color)
            border: QColor = color(colors.border_strong)
            stripe: QColor = color(colors.surface)
            selected: QColor = color(colors.surface_hover)
            warning: QColor = color(colors.warning)
            width: int = self.width()

            painter.setPen(secondary)
            for frame in range(self.view.frameCount()):
                number: int = frame + 1
                if number == 1 or number % 5 == 0:
                    painter.drawText(
                        QRect(self.frame_x(frame), 0, 40, self.HEADER_HEIGHT),
                        Qt.AlignmentFlag.AlignVCenter,
                        str(number),
                    )

            for row, layer in enumerate(self.view.layers()):
                top: int = self.HEADER_HEIGHT + row * self.ROW_HEIGHT
                if row == self.view.currentLayer():
                    painter.fillRect(0, top, width, self.ROW_HEIGHT, selected)
                elif row % 2 == 1:
                    painter.fillRect(0, top, width, self.ROW_HEIGHT, stripe)

                x: int = 6
                if layer.icon is not None:
                    layer.icon.paint(painter, QRect(x, top + 3, 16, 16))
                    x += 22
                painter.setPen(text)
                painter.drawText(
                    QRect(x, top, self.NAME_WIDTH - x - 4, self.ROW_HEIGHT),
                    Qt.AlignmentFlag.AlignVCenter,
                    painter.fontMetrics().elidedText(
                        layer.name, Qt.TextElideMode.ElideRight, self.NAME_WIDTH - x - 4
                    ),
                )

                outline = QPen(primary if row == self.view.currentLayer() else border)
                for first, last in layer.spans:
                    rect = QRectF(
                        self.frame_x(first) + 1,
                        top + 3,
                        (last - first + 1) * self.FRAME_WIDTH - 2,
                        self.ROW_HEIGHT - 6,
                    )
                    painter.setPen(outline)
                    painter.setBrush(Qt.BrushStyle.NoBrush)
                    painter.drawRoundedRect(rect, 3, 3)
                    painter.setPen(Qt.PenStyle.NoPen)
                    painter.setBrush(primary)
                    painter.drawEllipse(QRectF(self.frame_x(first) + 5, top + 8, 6, 6))
                for frame in layer.markers:
                    painter.setPen(Qt.PenStyle.NoPen)
                    painter.setBrush(warning)
                    painter.drawEllipse(QRectF(self.frame_x(frame) + 5, top + 8, 6, 6))

            current: int = self.view.currentFrame()
            if 0 <= current < self.view.frameCount():
                x_center: int = self.frame_x(current) + self.FRAME_WIDTH // 2
                painter.setPen(QPen(primary, 2))
                painter.drawLine(x_center, self.HEADER_HEIGHT, x_center, self.height())
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(primary)
                box = QRectF(self.frame_x(current) - 2, 3, self.FRAME_WIDTH + 4, 18)
                painter.drawRoundedRect(box, 3, 3)
                painter.setPen(color(colors.bg_base))
                painter.drawText(box, Qt.AlignmentFlag.AlignCenter, str(current + 1))

    frameClicked = Signal(int)
    """
    Signal emitted when the user clicks a frame or drags the playhead to it.

    Args:
        int: Index of the frame.
    """

    layerClicked = Signal(int)
    """
    Signal emitted when the user clicks a layer.

    Args:
        int: Index of the layer.
    """

    __layers: list[Layer]
    __frame_count: int
    __current_frame: int
    __current_layer: int
    __canvas: _Canvas

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        """
        Args:
            parent (Optional[QWidget], optional): Parent widget. Defaults to None.
        """

        super().__init__(parent)

        self.__layers = []
        self.__frame_count = 0
        self.__current_frame = -1
        self.__current_layer = -1
        self.__canvas = TimelineView._Canvas(self)
        self.setObjectName("timeline_view")
        self.setWidget(self.__canvas)
        self.setWidgetResizable(True)
        ThemeManager.get().theme_changed.connect(self.__on_theme_changed)

    def __on_theme_changed(self, _: Theme) -> None:
        """
        Updates the colors after the application theme changed.

        Args:
            _ (Theme): The new theme.
        """

        self.__canvas.update()

    def setTimeline(self, layers: list[Layer], frame_count: int) -> None:
        """
        Shows layers over a number of frames.

        Args:
            layers (list[Layer]): The layers, top to bottom.
            frame_count (int): Number of frames.
        """

        self.__layers = layers
        self.__frame_count = frame_count
        self.__current_layer = -1
        self.__canvas.setMinimumSize(self.__canvas.sizeHint())
        self.__canvas.update()

    def layers(self) -> list[Layer]:
        """
        Returns:
            list[Layer]: The layers.
        """

        return self.__layers

    def frameCount(self) -> int:
        """
        Returns:
            int: Number of frames.
        """

        return self.__frame_count

    def currentFrame(self) -> int:
        """
        Returns:
            int: Index of the frame under the playhead, or -1.
        """

        return self.__current_frame

    def setCurrentFrame(self, frame: int) -> None:
        """
        Moves the playhead without emitting `frameClicked`.

        Args:
            frame (int): Index of the frame.
        """

        self.__current_frame = frame
        self.__canvas.update()

    def currentLayer(self) -> int:
        """
        Returns:
            int: Index of the selected layer, or -1.
        """

        return self.__current_layer

    def setCurrentLayer(self, layer: int) -> None:
        """
        Selects a layer without emitting `layerClicked`.

        Args:
            layer (int): Index of the layer.
        """

        self.__current_layer = layer
        self.__canvas.update()
