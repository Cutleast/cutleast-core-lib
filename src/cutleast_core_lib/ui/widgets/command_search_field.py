"""
Copyright (c) Cutleast
"""

from typing import Optional

from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QWidget

from ..utilities.icon_provider import IconProvider
from .elided_label import ElidedLabel


class CommandSearchField(QPushButton):
    """
    Search field look-alike for title bars, like the command center of VS Code: a
    search icon, a centered text (e.g. the window title) and a shortcut hint. It
    behaves like a button; connect `clicked` to open a command palette.

    Styled through the `command_search_field` object name and the
    `command_search_shortcut` property of the hint.
    """

    ICON_SIZE: int = 14
    """Edge length of the search icon in pixels."""

    __icon_label: QLabel
    __text_label: ElidedLabel
    __shortcut_label: QLabel

    def __init__(
        self, text: str = "", shortcut: str = "", parent: Optional[QWidget] = None
    ) -> None:
        """
        Args:
            text (str, optional): Centered text. Defaults to "".
            shortcut (str, optional): Shortcut hint, e.g. `Ctrl+K`. Defaults to "".
            parent (Optional[QWidget], optional): Parent widget. Defaults to None.
        """

        super().__init__(parent)

        self.__init_ui()
        self.setText(text)
        self.setShortcutHint(shortcut)

    def __init_ui(self) -> None:
        """
        Initializes the user interface.
        """

        self.setObjectName("command_search_field")
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        hlayout = QHBoxLayout(self)
        hlayout.setContentsMargins(10, 0, 4, 0)
        hlayout.setSpacing(8)

        self.__icon_label = QLabel()
        self.__icon_label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        IconProvider.bind_qta_icon(
            self.__icon_label,
            lambda icon: self.__icon_label.setPixmap(
                icon.pixmap(QSize(self.ICON_SIZE, self.ICON_SIZE))
            ),
            "mdi6.magnify",
            color=IconProvider.Color.Secondary,
        )
        hlayout.addWidget(self.__icon_label)

        self.__text_label = ElidedLabel()
        self.__text_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.__text_label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        hlayout.addWidget(self.__text_label, stretch=1)

        self.__shortcut_label = QLabel()
        self.__shortcut_label.setProperty("command_search_shortcut", True)
        self.__shortcut_label.setAttribute(
            Qt.WidgetAttribute.WA_TransparentForMouseEvents
        )
        hlayout.addWidget(self.__shortcut_label)

    def setText(self, text: str) -> None:  # type: ignore[override]
        """
        Sets the centered text.

        Args:
            text (str): The text.
        """

        self.__text_label.setText(text)
        self.setToolTip(text)

    def text(self) -> str:  # type: ignore[override]
        """
        Returns:
            str: The centered text.
        """

        return self.__text_label.text()

    def setShortcutHint(self, shortcut: str) -> None:
        """
        Sets the shortcut hint at the right edge; hidden if empty.

        Args:
            shortcut (str): The shortcut, e.g. `Ctrl+K`.
        """

        self.__shortcut_label.setText(shortcut)
        self.__shortcut_label.setVisible(bool(shortcut))
