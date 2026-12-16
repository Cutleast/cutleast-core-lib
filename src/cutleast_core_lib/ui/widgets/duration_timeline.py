"""
Copyright (c) Cutleast
"""

import math
from typing import Optional, override

from pydantic import BaseModel
from PySide6.QtCore import QEvent, QPointF, QRect, QRectF, QSize, Qt, Signal
from PySide6.QtGui import (
    QColor,
    QFont,
    QKeyEvent,
    QMouseEvent,
    QPainter,
    QPaintEvent,
    QPen,
    QResizeEvent,
    QWheelEvent,
)
from PySide6.QtWidgets import QAbstractScrollArea, QWidget

from ..theme.manager import ThemeManager
from ..theme.models.theme import Theme


class DurationTimeline(QAbstractScrollArea):
    """
    Timeline that shows how long after a common start something happened, e.g. the start
    of apps after the logon: a header with a time axis, a fixed column with names and one
    row per entry with a bar that ends at its time. Rows look like the ones of tree views
    and bars like the ones of progress bars.

    Ctrl + mouse wheel zooms. By default, the whole time fits into the view.

    The frame is styled through the `duration_timeline` object name. Other colors come
    from the theme.
    """

    class Row(BaseModel, frozen=True):
        """
        Row of the timeline.
        """

        name: str
        """Name shown in the first column."""

        seconds: Optional[float] = None
        """Time after the start in seconds or None if there is no time."""

        note: str = ""
        """Text shown instead of the bar if there is no time."""

        enabled: bool = True
        """Whether the name is shown in the regular text color."""

    NAME_WIDTH: int = 220
    """Width of the column with the names."""

    HEADER_HEIGHT: int = 26
    """Height of the header."""

    ROW_HEIGHT: int = 24
    """Height of a row."""

    PADDING: int = 12
    """Horizontal padding of the columns."""

    LABEL_WIDTH: int = 64
    """Space for the time behind a bar."""

    BAR_HEIGHT: int = 4
    """Height of a bar."""

    MIN_TICK_DISTANCE: int = 64
    """Minimum distance between two labels of the time axis."""

    TICK_STEPS: list[int] = [1, 2, 5, 10, 15, 30, 60, 120, 300, 600, 1800, 3600]
    """Possible distances between two labels of the time axis in seconds."""

    ZOOM_FACTOR: float = 1.25
    """Factor of a single zoom step."""

    MAX_SCALE: float = 200.0
    """Maximum zoom in pixels per second."""

    currentRowChanged = Signal(int)
    """
    Signal emitted when the user selects another row.

    Args:
        int: Index of the row.
    """

    __rows: list[Row]
    __duration: float
    __current_row: int
    __hovered_row: int
    __scale: Optional[float]

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        """
        Args:
            parent (Optional[QWidget], optional): Parent widget. Defaults to None.
        """

        super().__init__(parent)

        self.__rows = []
        self.__duration = 1.0
        self.__current_row = -1
        self.__hovered_row = -1
        self.__scale = None

        self.setObjectName("duration_timeline")
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.viewport().setMouseTracking(True)
        self.verticalScrollBar().setSingleStep(DurationTimeline.ROW_HEIGHT)
        self.horizontalScrollBar().setSingleStep(DurationTimeline.ROW_HEIGHT)

        ThemeManager.get().theme_changed.connect(self.__on_theme_changed)

    def __on_theme_changed(self, _: Theme) -> None:
        """
        Repaints the widget after the application theme changed.

        Args:
            _ (Theme): The new theme.
        """

        self.viewport().update()

    @staticmethod
    def formatSeconds(seconds: float) -> str:
        """
        Formats a time like the timeline does.

        Args:
            seconds (float): The time in seconds.

        Returns:
            str: The formatted time, e.g. `0:14` or `1:05:20`.
        """

        minutes, secs = divmod(round(seconds), 60)
        hours, minutes = divmod(minutes, 60)

        return f"{hours}:{minutes:02}:{secs:02}" if hours else f"{minutes}:{secs:02}"

    def setRows(self, rows: list[Row], duration: float) -> None:
        """
        Sets the rows and clears the selection.

        Args:
            rows (list[Row]): The rows, top to bottom.
            duration (float): The time in seconds that is covered by the time axis.
        """

        self.__rows = rows
        self.__duration = max(1.0, duration)
        self.__current_row = -1
        self.__hovered_row = -1
        self.__update_scroll_bars()

    def rows(self) -> list[Row]:
        """
        Returns:
            list[Row]: The rows.
        """

        return self.__rows

    def currentRow(self) -> int:
        """
        Returns:
            int: Index of the selected row or -1.
        """

        return self.__current_row

    def setCurrentRow(self, row: int) -> None:
        """
        Selects a row and scrolls to it without emitting `currentRowChanged`.

        Args:
            row (int): Index of the row.
        """

        self.__current_row = row

        top: int = row * DurationTimeline.ROW_HEIGHT
        bottom: int = top + DurationTimeline.ROW_HEIGHT
        scroll_bar = self.verticalScrollBar()
        if top < scroll_bar.value():
            scroll_bar.setValue(top)
        elif bottom > scroll_bar.value() + self.__rows_height():
            scroll_bar.setValue(bottom - self.__rows_height())

        self.viewport().update()

    def zoomIn(self) -> None:
        """
        Zooms in by one step.
        """

        self.__zoom(DurationTimeline.ZOOM_FACTOR, self.__chart_width() / 2)

    def zoomOut(self) -> None:
        """
        Zooms out by one step, at most until the whole time fits into the view.
        """

        self.__zoom(1 / DurationTimeline.ZOOM_FACTOR, self.__chart_width() / 2)

    def zoomToFit(self) -> None:
        """
        Fits the whole time into the view.
        """

        self.__scale = None
        self.__update_scroll_bars()

    def __select_row(self, row: int) -> None:
        """
        Selects a row for the user.

        Args:
            row (int): Index of the row.
        """

        if row != self.__current_row:
            self.setCurrentRow(row)
            self.currentRowChanged.emit(row)

    def __chart_width(self) -> int:
        """
        Returns:
            int: Width of the visible part of the chart.
        """

        return max(1, self.viewport().width() - DurationTimeline.NAME_WIDTH)

    def __rows_height(self) -> int:
        """
        Returns:
            int: Height of the visible part of the rows.
        """

        return max(1, self.viewport().height() - DurationTimeline.HEADER_HEIGHT)

    def __get_fit_scale(self) -> float:
        """
        Returns:
            float: Pixels per second that make the whole time fit into the view.
        """

        available: int = (
            self.__chart_width()
            - 2 * DurationTimeline.PADDING
            - DurationTimeline.LABEL_WIDTH
        )
        return max(1, available) / self.__duration

    def __get_scale(self) -> float:
        """
        Returns:
            float: Pixels per second.
        """

        return self.__scale or self.__get_fit_scale()

    def __get_x(self, seconds: float) -> float:
        """
        Args:
            seconds (float): A time in seconds.

        Returns:
            float: Its horizontal position within the viewport.
        """

        return (
            DurationTimeline.NAME_WIDTH
            + DurationTimeline.PADDING
            + seconds * self.__get_scale()
            - self.horizontalScrollBar().value()
        )

    def __get_row_at(self, y: float) -> int:
        """
        Args:
            y (float): Vertical position within the viewport.

        Returns:
            int: Index of the row at the position or -1.
        """

        if y < DurationTimeline.HEADER_HEIGHT:
            return -1

        offset: float = (
            y - DurationTimeline.HEADER_HEIGHT + self.verticalScrollBar().value()
        )
        row: int = int(offset) // DurationTimeline.ROW_HEIGHT

        return row if row < len(self.__rows) else -1

    def __zoom(self, factor: float, anchor: float) -> None:
        """
        Zooms and keeps the time at the anchor in place.

        Args:
            factor (float): Factor of the zoom.
            anchor (float): Horizontal position within the chart.
        """

        scroll_bar = self.horizontalScrollBar()
        old_scale: float = self.__get_scale()
        seconds: float = (
            scroll_bar.value() + anchor - DurationTimeline.PADDING
        ) / old_scale

        self.__scale = min(old_scale * factor, DurationTimeline.MAX_SCALE)
        self.__update_scroll_bars()
        scroll_bar.setValue(
            round(seconds * self.__get_scale() + DurationTimeline.PADDING - anchor)
        )

    def __update_scroll_bars(self) -> None:
        """
        Adapts the scroll bars to the rows, the zoom and the size.
        """

        # The horizontal scroll bar only depends on the zoom. If it depended on the size
        # of the viewport, showing one scroll bar could toggle the other one endlessly.
        if self.__scale is not None and self.__scale <= self.__get_fit_scale():
            self.__scale = None
        policy: Qt.ScrollBarPolicy = (
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
            if self.__scale is None
            else Qt.ScrollBarPolicy.ScrollBarAlwaysOn
        )
        if self.horizontalScrollBarPolicy() != policy:
            self.setHorizontalScrollBarPolicy(policy)

        hidden_width: float = 0.0
        if self.__scale is not None:
            content_width: float = (
                self.__duration * self.__scale
                + 2 * DurationTimeline.PADDING
                + DurationTimeline.LABEL_WIDTH
            )
            hidden_width = max(0.0, content_width - self.__chart_width())
        self.horizontalScrollBar().setRange(0, math.ceil(hidden_width))
        self.horizontalScrollBar().setPageStep(self.__chart_width())

        content_height: int = len(self.__rows) * DurationTimeline.ROW_HEIGHT
        self.verticalScrollBar().setRange(
            0, max(0, content_height - self.__rows_height())
        )
        self.verticalScrollBar().setPageStep(self.__rows_height())
        self.viewport().update()

    @override
    def sizeHint(self) -> QSize:
        return QSize(800, 400)

    @override
    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)

        self.__update_scroll_bars()

    @override
    def wheelEvent(self, event: QWheelEvent) -> None:
        if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            self.__zoom(
                DurationTimeline.ZOOM_FACTOR ** (event.angleDelta().y() / 120),
                max(0.0, event.position().x() - DurationTimeline.NAME_WIDTH),
            )
            event.accept()
            return

        super().wheelEvent(event)

    @override
    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        self.__set_hovered_row(self.__get_row_at(event.position().y()))

    @override
    def viewportEvent(self, event: QEvent) -> bool:
        if event.type() == QEvent.Type.Leave:
            self.__set_hovered_row(-1)

        return super().viewportEvent(event)

    def __set_hovered_row(self, row: int) -> None:
        """
        Args:
            row (int): Index of the row under the mouse or -1.
        """

        if row != self.__hovered_row:
            self.__hovered_row = row
            self.viewport().update()

    @override
    def mousePressEvent(self, event: QMouseEvent) -> None:
        row: int = self.__get_row_at(event.position().y())
        if row >= 0:
            self.__select_row(row)

    @override
    def keyPressEvent(self, event: QKeyEvent) -> None:
        step: int = 0
        if event.key() == Qt.Key.Key_Up:
            step = -1
        elif event.key() == Qt.Key.Key_Down:
            step = 1
        if not step or not self.__rows:
            super().keyPressEvent(event)
            return

        self.__select_row(min(max(self.__current_row + step, 0), len(self.__rows) - 1))

    @override
    def paintEvent(self, event: QPaintEvent) -> None:
        painter = QPainter(self.viewport())
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        width: int = self.viewport().width()
        height: int = self.viewport().height()
        rows_rect = QRect(0, DurationTimeline.HEADER_HEIGHT, width, self.__rows_height())
        chart_rect = QRect(DurationTimeline.NAME_WIDTH, 0, self.__chart_width(), height)

        painter.setClipRect(rows_rect)
        self.__paint_row_backgrounds(painter)
        painter.setClipping(False)
        self.__paint_header_background(painter)
        painter.setClipRect(chart_rect)
        self.__paint_axis(painter)
        painter.setClipRect(rows_rect)
        self.__paint_names(painter)
        painter.setClipRect(rows_rect.intersected(chart_rect))
        self.__paint_bars(painter)

    @staticmethod
    def __get_color(token: str) -> QColor:
        """
        Args:
            token (str): A theme token.

        Returns:
            QColor: Its color in the current theme.
        """

        return QColor(ThemeManager.get().theme.resolve(token))

    def __get_visible_rows(self) -> list[tuple[int, Row, QRect]]:
        """
        Returns:
            list[tuple[int, Row, QRect]]: Index, row and area of the visible rows.
        """

        offset: int = self.verticalScrollBar().value()
        first: int = offset // DurationTimeline.ROW_HEIGHT
        count: int = self.__rows_height() // DurationTimeline.ROW_HEIGHT + 2

        return [
            (
                index,
                row,
                QRect(
                    0,
                    DurationTimeline.HEADER_HEIGHT
                    + index * DurationTimeline.ROW_HEIGHT
                    - offset,
                    self.viewport().width(),
                    DurationTimeline.ROW_HEIGHT,
                ),
            )
            for index, row in enumerate(self.__rows[first : first + count], start=first)
        ]

    def __paint_row_backgrounds(self, painter: QPainter) -> None:
        """
        Args:
            painter (QPainter): The painter of the viewport.
        """

        colors = ThemeManager.get().theme.colors

        for index, _, rect in self.__get_visible_rows():
            if self.isEnabled() and index in (self.__current_row, self.__hovered_row):
                painter.fillRect(rect, self.__get_color(colors.surface_hover))
            elif index % 2 == 1:
                painter.fillRect(rect, self.__get_color(colors.bg_subtle))

    def __paint_header_background(self, painter: QPainter) -> None:
        """
        Args:
            painter (QPainter): The painter of the viewport.
        """

        colors = ThemeManager.get().theme.colors
        rect = QRect(0, 0, self.viewport().width(), DurationTimeline.HEADER_HEIGHT)

        painter.fillRect(rect, self.__get_color(colors.surface))
        painter.fillRect(
            rect.adjusted(0, rect.height() - 1, 0, 0), self.__get_color(colors.border)
        )

    def __paint_axis(self, painter: QPainter) -> None:
        """
        Paints the times in the header and their lines.

        Args:
            painter (QPainter): The painter of the viewport.
        """

        theme = ThemeManager.get().theme
        scale: float = self.__get_scale()
        step: int = next(
            (
                step
                for step in DurationTimeline.TICK_STEPS
                if step * scale >= DurationTimeline.MIN_TICK_DISTANCE
            ),
            DurationTimeline.TICK_STEPS[-1],
        )

        header_font = QFont(self.font())
        header_font.setWeight(QFont.Weight(theme.texts.emphasized.weight))
        painter.setFont(header_font)
        line_color: QColor = self.__get_color(theme.colors.border)
        text_color: QColor = self.__get_color(
            theme.texts.subtitle.color
            if self.isEnabled()
            else theme.texts.secondary.color
        )

        first: int = math.floor(self.horizontalScrollBar().value() / scale / step)
        second: int = first * step
        while (x := self.__get_x(second)) < self.viewport().width():
            painter.setPen(QPen(line_color, 1))
            painter.drawLine(QPointF(x, 0), QPointF(x, self.viewport().height()))
            painter.setPen(text_color)
            painter.drawText(
                QRect(
                    round(x) + 4,
                    0,
                    DurationTimeline.MIN_TICK_DISTANCE,
                    DurationTimeline.HEADER_HEIGHT,
                ),
                Qt.AlignmentFlag.AlignVCenter,
                DurationTimeline.formatSeconds(second),
            )
            second += step

        painter.setFont(self.font())

    def __paint_names(self, painter: QPainter) -> None:
        """
        Args:
            painter (QPainter): The painter of the viewport.
        """

        theme = ThemeManager.get().theme
        width: int = DurationTimeline.NAME_WIDTH - 2 * DurationTimeline.PADDING

        for index, row, rect in self.__get_visible_rows():
            token: str = theme.texts.text.color
            if not self.isEnabled() or not row.enabled:
                token = theme.texts.secondary.color
            elif index == self.__current_row:
                token = theme.colors.primary_fg
            painter.setPen(self.__get_color(token))
            painter.drawText(
                QRect(DurationTimeline.PADDING, rect.y(), width, rect.height()),
                Qt.AlignmentFlag.AlignVCenter,
                painter.fontMetrics().elidedText(
                    row.name, Qt.TextElideMode.ElideRight, width
                ),
            )

    def __paint_bars(self, painter: QPainter) -> None:
        """
        Paints the bars with their times or the notes of the rows.

        Args:
            painter (QPainter): The painter of the viewport.
        """

        theme = ThemeManager.get().theme
        secondary_color: QColor = self.__get_color(theme.texts.secondary.color)
        text_color: QColor = (
            self.__get_color(theme.texts.text.color)
            if self.isEnabled()
            else secondary_color
        )
        bar_color: QColor = self.__get_color(
            theme.colors.primary if self.isEnabled() else theme.colors.surface_pressed
        )
        start: float = self.__get_x(0)

        for _, row, rect in self.__get_visible_rows():
            if row.seconds is None:
                painter.setPen(secondary_color)
                painter.drawText(
                    rect.adjusted(
                        DurationTimeline.NAME_WIDTH + DurationTimeline.PADDING, 0, 0, 0
                    ),
                    Qt.AlignmentFlag.AlignVCenter,
                    row.note,
                )
                continue

            end: float = self.__get_x(row.seconds)
            height: int = DurationTimeline.BAR_HEIGHT
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(bar_color)
            painter.drawRoundedRect(
                QRectF(
                    start,
                    rect.center().y() - height / 2 + 1,
                    max(end - start, height),
                    height,
                ),
                2,
                2,
            )
            painter.setPen(text_color)
            painter.drawText(
                QRect(
                    round(end) + 8,
                    rect.y(),
                    DurationTimeline.LABEL_WIDTH,
                    rect.height(),
                ),
                Qt.AlignmentFlag.AlignVCenter,
                DurationTimeline.formatSeconds(row.seconds),
            )
