"""
Copyright (c) Cutleast
"""

from typing import Optional, override

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QSizePolicy, QWidget

from ..theme.manager import ThemeManager
from .elided_label import ElidedLabel


class ShortcutButton(QPushButton):
    """
    Button with a left-aligned text and a right-aligned shortcut in the secondary style.
    The shortcut may also be another short value, e.g. a duration.

    Styled through the `icon_label`, `text_label` and `shortcut_label` object names and
    the `has_icon` property.
    """

    __icon: QIcon

    __icon_label: QLabel
    __text_label: ElidedLabel
    __shortcut_label: QLabel

    def __init__(
        self, text: str = "", shortcut: str = "", parent: Optional[QWidget] = None
    ) -> None:
        """
        Args:
            text (str, optional): The text. Defaults to "".
            shortcut (str, optional):
                The shortcut, only for display, e.g. `Ctrl+K`. Defaults to "".
            parent (Optional[QWidget], optional): Parent widget. Defaults to None.
        """

        super().__init__(parent)

        self.__icon = QIcon()

        self.__init_ui()
        self.setText(text)
        self.setShortcutText(shortcut)
        self.setIcon(QIcon())

    def __init_ui(self) -> None:
        """
        Initializes the user interface.
        """

        self.setSizePolicy(QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)

        hlayout = QHBoxLayout(self)
        hlayout.setContentsMargins(0, 0, 0, 0)

        self.__icon_label = QLabel()
        self.__icon_label.setObjectName("icon_label")
        hlayout.addWidget(self.__icon_label)

        self.__text_label = ElidedLabel()
        self.__text_label.setObjectName("text_label")
        hlayout.addWidget(self.__text_label, stretch=1)

        self.__shortcut_label = QLabel()
        self.__shortcut_label.setObjectName("shortcut_label")
        hlayout.addWidget(self.__shortcut_label)

        for label in (self.__icon_label, self.__text_label, self.__shortcut_label):
            label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

    @override
    def sizeHint(self) -> QSize:
        # The base class only knows the size of its own, empty text
        height: int = super().sizeHint().height()
        layout = self.layout()
        width: int = layout.sizeHint().width() if layout is not None else 0

        return QSize(width, height)

    @override
    def setText(self, text: str) -> None:
        self.__text_label.setText(text)
        self.setAccessibleName(text)

    @override
    def text(self) -> str:
        return self.__text_label.text()

    def setShortcutText(self, shortcut: str) -> None:
        """
        Sets the shortcut that is displayed. This does not create a shortcut.

        Args:
            shortcut (str): The shortcut, e.g. `Ctrl+K`; hidden if empty.
        """

        self.__shortcut_label.setText(shortcut)
        self.__shortcut_label.setVisible(bool(shortcut))

    def shortcutText(self) -> str:
        """
        Returns:
            str: The displayed shortcut.
        """

        return self.__shortcut_label.text()

    @override
    def setIcon(self, icon: QIcon | object) -> None:
        self.__icon = QIcon(icon)  # type: ignore[call-overload]
        size: int = ThemeManager.get().theme.metrics.icon
        self.__icon_label.setPixmap(self.__icon.pixmap(size, size))

        has_icon: bool = not self.__icon.isNull()
        self.__icon_label.setVisible(has_icon)
        self.setProperty("has_icon", has_icon)
        ThemeManager.update_widget_styles(self.__text_label)

    @override
    def icon(self) -> QIcon:
        return self.__icon
