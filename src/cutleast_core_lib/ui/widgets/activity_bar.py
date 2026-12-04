"""
Copyright (c) Cutleast
"""

from typing import Optional

from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtWidgets import QButtonGroup, QToolButton, QVBoxLayout, QWidget

from ..utilities.icon_provider import IconProvider


class ActivityBar(QWidget):
    """
    Vertical bar at the edge of a window that switches between the main views of an
    application, like the activity bar of VS Code: one checkable item per view with
    an icon and a short label, and optional action buttons at the bottom.

    Styled through the `activity_bar` object name and the `activity_item` and
    `activity_action` properties.
    """

    ICON_SIZE: int = 24
    """Edge length of the item icons in pixels."""

    WIDTH: int = 48
    """Width of the bar in pixels; the items are 44 pixels wide (see the style)."""

    currentChanged = Signal(int)
    """
    Signal emitted when the user selects another item.

    Args:
        int: Index of the selected item.
    """

    __items: list[QToolButton]
    __group: QButtonGroup
    __vlayout: QVBoxLayout
    __actions_layout: QVBoxLayout

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        """
        Args:
            parent (Optional[QWidget], optional): Parent widget. Defaults to None.
        """

        super().__init__(parent)

        self.__items = []
        self.__init_ui()

        self.__group.idClicked.connect(self.currentChanged.emit)

    def __init_ui(self) -> None:
        """
        Initializes the user interface.
        """

        self.setObjectName("activity_bar")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setFixedWidth(ActivityBar.WIDTH)

        self.__vlayout = QVBoxLayout()
        self.__vlayout.setContentsMargins(2, 8, 2, 8)
        self.__vlayout.setSpacing(4)
        self.setLayout(self.__vlayout)

        self.__group = QButtonGroup(self)
        self.__group.setExclusive(True)

        self.__vlayout.addStretch()
        self.__actions_layout = QVBoxLayout()
        self.__actions_layout.setSpacing(4)
        self.__vlayout.addLayout(self.__actions_layout)

    def addItem(self, icon_name: str, text: str, tool_tip: str = "") -> int:
        """
        Adds an item for a view.

        Args:
            icon_name (str): Name of a qtawesome icon, e.g. `mdi6.file-tree`.
            text (str): Short label below the icon.
            tool_tip (str, optional): Tool tip; defaults to the label.

        Returns:
            int: Index of the new item.
        """

        button = QToolButton()
        button.setProperty("activity_item", True)
        button.setText(text)
        button.setToolTip(tool_tip or text)
        button.setCheckable(True)
        button.setAutoRaise(True)
        button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        button.setIconSize(QSize(ActivityBar.ICON_SIZE, ActivityBar.ICON_SIZE))
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        IconProvider.bind_qta_icon(
            button,
            button.setIcon,
            icon_name,
            color=IconProvider.Color.Secondary,
            color_active=IconProvider.Color.Text,
            color_on=IconProvider.Color.Primary,
        )

        index: int = len(self.__items)
        self.__group.addButton(button, index)
        self.__vlayout.insertWidget(index, button)
        self.__items.append(button)
        if index == 0:
            button.setChecked(True)

        return index

    def addActionButton(self, icon_name: str, tool_tip: str) -> QToolButton:
        """
        Adds an action button to the bottom of the bar, e.g. notifications or
        settings.

        Args:
            icon_name (str): Name of a qtawesome icon.
            tool_tip (str): Tool tip of the button.

        Returns:
            QToolButton: The button; connect to its `clicked` signal.
        """

        button = QToolButton()
        button.setProperty("activity_action", True)
        button.setToolTip(tool_tip)
        button.setAutoRaise(True)
        button.setIconSize(QSize(ActivityBar.ICON_SIZE, ActivityBar.ICON_SIZE))
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        IconProvider.bind_qta_icon(
            button,
            button.setIcon,
            icon_name,
            color=IconProvider.Color.Secondary,
            color_active=IconProvider.Color.Text,
        )
        self.__actions_layout.addWidget(button, alignment=Qt.AlignmentFlag.AlignHCenter)

        return button

    def count(self) -> int:
        """
        Returns:
            int: Number of items.
        """

        return len(self.__items)

    def currentIndex(self) -> int:
        """
        Returns:
            int: Index of the selected item, or -1 if there are no items.
        """

        return self.__group.checkedId()

    def setCurrentIndex(self, index: int) -> None:
        """
        Selects an item without emitting `currentChanged`.

        Args:
            index (int): Index of the item.
        """

        if 0 <= index < len(self.__items):
            self.__items[index].setChecked(True)
