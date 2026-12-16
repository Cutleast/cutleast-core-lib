"""
Copyright (c) Cutleast
"""

from typing import Optional, override

from PySide6.QtCore import QObject, QRect, QSize, Qt, Signal
from PySide6.QtGui import QIcon, QPainter, QPaintEvent
from PySide6.QtWidgets import QPushButton, QVBoxLayout, QWidget

from ..theme.manager import ThemeManager
from ..utilities.icon_provider import IconProvider
from .smooth_scroll_area import SmoothScrollArea


class NavigationBar(QWidget):
    """
    Wide vertical bar at the edge of a window that switches between the pages of an
    application: items with an icon and a label, expandable groups of items and action
    buttons at the bottom.

    Styled through the `navigation_bar` object name and the `navigation_item` and
    `navigation_child` properties.
    """

    WIDTH: int = 220
    """Width of the bar in pixels."""

    currentChanged = Signal(int)
    """
    Signal emitted when another item becomes the current one.

    Args:
        int: Index of the item.
    """

    class _Item(QPushButton):
        """
        Item, group header or action button.
        """

        def __init__(self, icon_name: str, text: str) -> None:
            """
            Args:
                icon_name (str): Name of a qtawesome icon, e.g. `mdi6.home`.
                text (str): The label.
            """

            super().__init__(text)

            size: int = ThemeManager.get().theme.metrics.icon
            self.setProperty("navigation_item", True)
            self.setIconSize(QSize(size, size))
            IconProvider.bind_qta_icon(self, self.setIcon, icon_name)

    class _GroupHeader(_Item):
        """
        Header of a group with an arrow at the right edge.
        """

        __arrow: QIcon
        __arrow_target: QObject

        def __init__(self, icon_name: str, text: str) -> None:
            """
            Args:
                icon_name (str): Name of a qtawesome icon, e.g. `mdi6.laptop`.
                text (str): The label.
            """

            super().__init__(icon_name, text)

            self.__arrow = QIcon()
            # The icon provider keeps only one binding per object
            self.__arrow_target = QObject(self)

        def setExpanded(self, expanded: bool) -> None:
            """
            Args:
                expanded (bool): Whether the arrow shows an expanded group.
            """

            IconProvider.bind_qta_icon(
                self.__arrow_target,
                self.__set_arrow,
                "mdi6.chevron-up" if expanded else "mdi6.chevron-down",
                color=IconProvider.Color.Secondary,
            )

        def __set_arrow(self, arrow: QIcon) -> None:
            """
            Args:
                arrow (QIcon): The arrow in the colors of the current theme.
            """

            self.__arrow = arrow
            self.update()

        @override
        def paintEvent(self, event: QPaintEvent) -> None:
            super().paintEvent(event)

            size: int = self.iconSize().width()
            margin: int = (self.height() - size) // 2
            self.__arrow.paint(
                QPainter(self),
                QRect(self.width() - size - margin, margin, size, size),
            )

    class Group(QWidget):
        """
        Expandable group of items. Create it with `NavigationBar.addGroup()`.
        """

        __header: NavigationBar._GroupHeader
        __content: QWidget
        __content_vlayout: QVBoxLayout

        def __init__(self, icon_name: str, text: str) -> None:
            """
            Args:
                icon_name (str): Name of a qtawesome icon, e.g. `mdi6.laptop`.
                text (str): The label.
            """

            super().__init__()

            vlayout = QVBoxLayout(self)
            vlayout.setContentsMargins(0, 0, 0, 0)
            vlayout.setSpacing(2)

            self.__header = NavigationBar._GroupHeader(icon_name, text)
            vlayout.addWidget(self.__header)

            self.__content = QWidget()
            self.__content_vlayout = QVBoxLayout(self.__content)
            self.__content_vlayout.setContentsMargins(0, 0, 0, 0)
            self.__content_vlayout.setSpacing(2)
            vlayout.addWidget(self.__content)

            self.setExpanded(True)
            self.__header.clicked.connect(
                lambda: self.setExpanded(not self.isExpanded())
            )

        def isExpanded(self) -> bool:
            """
            Returns:
                bool: Whether the items of the group are shown.
            """

            return not self.__content.isHidden()

        def setExpanded(self, expanded: bool) -> None:
            """
            Args:
                expanded (bool): Whether the items of the group are shown.
            """

            self.__content.setVisible(expanded)
            self.__header.setExpanded(expanded)

        def _add_item(self, item: NavigationBar._Item) -> None:
            """
            Args:
                item (NavigationBar._Item): The item to add.
            """

            item.setProperty("navigation_child", True)
            self.__content_vlayout.addWidget(item)

    __items: list[_Item]
    __groups: dict[int, Group]
    __current_index: int

    __items_vlayout: QVBoxLayout
    __actions_vlayout: QVBoxLayout

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        """
        Args:
            parent (Optional[QWidget], optional): Parent widget. Defaults to None.
        """

        super().__init__(parent)

        self.__items = []
        self.__groups = {}
        self.__current_index = -1

        self.__init_ui()

    def __init_ui(self) -> None:
        """
        Initializes the user interface.
        """

        self.setObjectName("navigation_bar")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setFixedWidth(NavigationBar.WIDTH)

        vlayout = QVBoxLayout(self)
        vlayout.setContentsMargins(8, 8, 8, 8)
        vlayout.setSpacing(8)

        scroll_area = SmoothScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        vlayout.addWidget(scroll_area, stretch=1)

        items_widget = QWidget()
        self.__items_vlayout = QVBoxLayout(items_widget)
        self.__items_vlayout.setContentsMargins(0, 0, 0, 0)
        self.__items_vlayout.setSpacing(2)
        self.__items_vlayout.setAlignment(Qt.AlignmentFlag.AlignTop)
        scroll_area.setWidget(items_widget)

        self.__actions_vlayout = QVBoxLayout()
        self.__actions_vlayout.setSpacing(2)
        vlayout.addLayout(self.__actions_vlayout)

    def addGroup(self, icon_name: str, text: str) -> Group:
        """
        Adds an expandable group.

        Args:
            icon_name (str): Name of a qtawesome icon, e.g. `mdi6.laptop`.
            text (str): The label.

        Returns:
            Group: The group; pass it to `addItem()`.
        """

        group = NavigationBar.Group(icon_name, text)
        self.__items_vlayout.addWidget(group)

        return group

    def addItem(self, icon_name: str, text: str, group: Optional[Group] = None) -> int:
        """
        Adds an item for a page. The first item becomes the current one.

        Args:
            icon_name (str): Name of a qtawesome icon, e.g. `mdi6.home`.
            text (str): The label.
            group (Optional[Group], optional):
                The group the item belongs to. Defaults to None.

        Returns:
            int: Index of the item.
        """

        item = NavigationBar._Item(icon_name, text)
        item.setCheckable(True)
        index: int = len(self.__items)
        self.__items.append(item)
        if group is None:
            self.__items_vlayout.addWidget(item)
        else:
            group._add_item(item)
            self.__groups[index] = group

        # Also checks the current item again, as a click on it unchecks it
        item.clicked.connect(lambda: self.setCurrentIndex(index))
        if index == 0:
            self.setCurrentIndex(0)

        return index

    def addActionButton(self, icon_name: str, text: str) -> QPushButton:
        """
        Adds an action button to the bottom of the bar, e.g. for the settings.

        Args:
            icon_name (str): Name of a qtawesome icon, e.g. `mdi6.cog`.
            text (str): The label.

        Returns:
            QPushButton: The button.
        """

        button = NavigationBar._Item(icon_name, text)
        self.__actions_vlayout.addWidget(button)

        return button

    def currentIndex(self) -> int:
        """
        Returns:
            int: Index of the current item or -1 if there are no items.
        """

        return self.__current_index

    def setCurrentIndex(self, index: int) -> None:
        """
        Makes an item the current one and expands its group.

        Args:
            index (int): Index of the item.
        """

        for item_index, item in enumerate(self.__items):
            item.setChecked(item_index == index)
        if index in self.__groups:
            self.__groups[index].setExpanded(True)

        if index != self.__current_index:
            self.__current_index = index
            self.currentChanged.emit(index)
