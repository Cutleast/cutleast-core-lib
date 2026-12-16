"""
Copyright (c) Cutleast
"""

from typing import Optional, override

from PySide6.QtCore import QEasingCurve, QRectF, QSize, Qt, QVariantAnimation
from PySide6.QtGui import QColor, QPainter, QPaintEvent, QPen
from PySide6.QtWidgets import QAbstractButton, QSizePolicy, QWidget

from ..theme.manager import ThemeManager
from ..theme.models.theme import Theme


class ToggleSwitch(QAbstractButton):
    """
    Switch for settings that take effect immediately. It behaves like a checkable button
    and uses the colors of check boxes: the fill tells the states apart and there is only
    an outline while it has the focus. Colors come from the theme.
    """

    TRACK_SIZE: QSize = QSize(36, 20)
    """Size of the switch; as high as the indicator of a check box."""

    KNOB_SIZE: int = 12
    """Diameter of the knob."""

    ANIMATION_DURATION: int = 100
    """Duration of the animation in milliseconds."""

    __position: float
    __animation: QVariantAnimation

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        """
        Args:
            parent (Optional[QWidget], optional): Parent widget. Defaults to None.
        """

        super().__init__(parent)

        self.__position = 0.0
        self.__animation = QVariantAnimation(self)
        self.__animation.setDuration(ToggleSwitch.ANIMATION_DURATION)
        self.__animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.__animation.valueChanged.connect(self.__set_position)

        self.setCheckable(True)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)

        self.toggled.connect(self.__on_toggled)
        ThemeManager.get().theme_changed.connect(self.__on_theme_changed)

    def __on_theme_changed(self, _: Theme) -> None:
        """
        Repaints the widget after the application theme changed.

        Args:
            _ (Theme): The new theme.
        """

        self.update()

    def __on_toggled(self, checked: bool) -> None:
        """
        Moves the knob to its new position.

        Args:
            checked (bool): Whether the switch is on.
        """

        self.__animation.stop()

        target: float = 1.0 if checked else 0.0
        if not self.isVisible():
            self.__set_position(target)
            return

        self.__animation.setStartValue(self.__position)
        self.__animation.setEndValue(target)
        self.__animation.start()

    def __set_position(self, position: float) -> None:
        """
        Args:
            position (float): Position of the knob from 0 (off) to 1 (on).
        """

        self.__position = position
        self.update()

    @override
    def sizeHint(self) -> QSize:
        return ToggleSwitch.TRACK_SIZE

    def __get_track_color(self) -> str:
        """
        Returns:
            str: The theme token of the track for the current state.
        """

        meta = ThemeManager.get().theme.meta
        colors = ThemeManager.get().theme.colors

        if self.isChecked():
            if not self.isEnabled():
                return meta.checked_bg_disabled
            return meta.checked_bg_hover if self.underMouse() else meta.checked_bg

        if not self.isEnabled():
            return colors.surface_disabled
        if self.isDown():
            return colors.surface_pressed
        return colors.surface_hover if self.underMouse() else colors.surface

    @override
    def paintEvent(self, event: QPaintEvent) -> None:
        theme = ThemeManager.get().theme

        def color(token: str) -> QColor:
            return QColor(theme.resolve(token))

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        track_color: QColor = color(self.__get_track_color())
        border_color: QColor = track_color
        if self.hasFocus():
            border_color = color(theme.colors.border_strong)
        elif not self.isEnabled():
            border_color = color(theme.colors.border)
        track = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        painter.setPen(QPen(border_color, 1))
        painter.setBrush(track_color)
        painter.drawRoundedRect(track, track.height() / 2, track.height() / 2)

        # Like the checkmark, the knob is black on `checked_bg` in both modes
        knob_color: QColor = (
            QColor(Qt.GlobalColor.black)
            if self.isChecked()
            else color(theme.texts.secondary.color)
        )
        size: int = ToggleSwitch.KNOB_SIZE
        margin: float = (self.height() - size) / 2
        distance: float = self.width() - size - 2 * margin
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(knob_color)
        painter.drawEllipse(
            QRectF(margin + distance * self.__position, margin, size, size)
        )
