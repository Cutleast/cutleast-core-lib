"""
Copyright (c) Cutleast
"""

from collections.abc import Sequence
from typing import Optional, override

from cutleast_core_lib.core.utilities.typing_utils import checked_cast
from cutleast_core_lib.ui.utilities.icon_provider import IconProvider
from cutleast_core_lib.ui.widgets.icon_button import IconButton
from cutleast_core_lib.ui.widgets.tab_widget import TabWidget
from PySide6.QtCore import QObject, QPoint, QRect, Qt, Signal
from PySide6.QtGui import QDrag, QDragEnterEvent, QDropEvent, QIcon
from PySide6.QtWidgets import QTabBar, QWidget

from .tile import Tile


class PanelGroup(TabWidget):
    """
    Presents registered content widgets as independently draggable tabs.
    """

    drag_started = Signal(str, QDrag)
    """
    Allows the workspace to configure MIME data and show its drop surface.

    Args:
        str: Content identifier.
        QDrag: Drag with a cursor pixmap, owned by the source bar.
    """

    drag_finished = Signal(str, Qt.DropAction)
    """
    Reports completion after the source bar restores its own transient state.

    Args:
        str: Content identifier.
        Qt.DropAction: Native drag result.
    """

    drag_entered = Signal(QDragEnterEvent)
    """Forwards incoming tab drags for workspace authentication."""

    tab_drop_requested = Signal(int, QDropEvent)
    """
    Requests an authenticated transfer into this group.

    Args:
        int: Insertion boundary in the current tab order.
        QDropEvent: Event to accept synchronously before deferring the transfer.
    """

    hide_requested = Signal(str)
    """
    Requests hiding a widget without destroying its content.

    Args:
        str: Content identifier.
    """

    __tab_bar: QTabBar
    __drag_identifier: Optional[str]

    @override
    def __init__(
        self,
        widgets: Sequence[tuple[str, QWidget]],
        active_identifier: Optional[str],
        parent: Optional[QWidget] = None,
    ) -> None:
        """
        Args:
            widgets (Sequence[tuple[str, QWidget]]): Ordered, visible registered widgets.
            active_identifier (Optional[str]): Preferred active identifier.
            parent (Optional[QWidget]): Owning workspace.
        """

        super().__init__(parent)

        self.__drag_identifier = None

        self.__init_ui(widgets, active_identifier)

        self.tabBar().dragStarted.connect(self.__on_drag_started)
        self.tabBar().dragFinished.connect(self.__on_drag_finished)
        self.tabBar().dragEntered.connect(self.drag_entered.emit)
        self.tabBar().dropRequested.connect(self.tab_drop_requested.emit)
        self.tabCloseRequested.connect(self.__on_close_requested)

    def __init_ui(
        self, widgets: Sequence[tuple[str, QWidget]], active_identifier: Optional[str]
    ) -> None:
        self.__tab_bar = self.tabBar()
        self.__tab_bar.setExpanding(False)
        self.__tab_bar.setElideMode(Qt.TextElideMode.ElideRight)
        self.__tab_bar.setUsesScrollButtons(True)
        self.__tab_bar.setToolTip(
            self.tr("Drag a tab to arrange panels or reorder tabs.")
        )
        self.setTabsClosable(True)
        self.__tab_bar.setMovable(True)

        self.setDuration(160)
        self.setMinimumSize(120, 100)

        for identifier, widget in widgets:
            tile: Tile = checked_cast(Tile, widget)
            icon: Optional[QIcon] = tile.get_icon()
            index: int = self.addTab(
                widget, icon if icon is not None else QIcon(), tile.get_title()
            )
            self.__tab_bar.setTabData(index, identifier)
            icon_target = QObject(self)
            IconProvider.bind_custom_icon(
                icon_target,
                lambda icon, id=identifier: self.__set_content_icon(id, icon),
                lambda t=tile: t.get_icon() or QIcon(),
            )
            if identifier == active_identifier:
                self.setCurrentWidget(widget)

        # Initial restoration selects content immediately, without a transition.
        self.pane().cancelAnimation()

    @override
    def addTab(
        self, widget: QWidget, icon_or_text: QIcon | str, text: str | None = None
    ) -> int:
        index: int = super().addTab(widget, icon_or_text, text)
        close_button = IconButton()
        close_button.setToolTip(self.tr("Close tab"))
        IconProvider.bind_qta_icon(close_button, close_button.setIcon, "mdi6.close")
        self.__tab_bar.setTabButton(
            index, QTabBar.ButtonPosition.RightSide, close_button
        )

        def request_tab_close() -> None:
            for tab_index in range(self.__tab_bar.count()):
                if (
                    self.__tab_bar.tabButton(tab_index, QTabBar.ButtonPosition.RightSide)
                    is close_button
                ):
                    self.__tab_bar.tabCloseRequested.emit(tab_index)
                    return

        close_button.clicked.connect(request_tab_close)

        return index

    @override
    def currentWidget(self) -> Optional[QWidget]:
        return self.widget(self.currentIndex())

    @property
    def identifiers(self) -> tuple[str, ...]:
        """Identifiers in the displayed tab order."""

        return tuple(
            checked_cast(str, self.__tab_bar.tabData(index))
            for index in range(self.count())
        )

    @property
    def active_identifier(self) -> str:
        """Identifier of the currently selected tab."""

        return self.identifiers[self.currentIndex()]

    def contains_tab_drop_position(self, global_position: QPoint) -> bool:
        """
        Checks the tab header across the full panel width, including unused space.

        Args:
            global_position (QPoint): Pointer position in screen coordinates.

        Returns:
            bool: Whether the pointer is inside the full-width tab drop area.
        """

        top: int = self.__tab_bar.mapTo(self, QPoint()).y()
        rectangle = QRect(0, top, self.width(), self.__tab_bar.height())
        return rectangle.contains(self.mapFromGlobal(global_position))

    def __set_content_icon(self, identifier: str, icon: QIcon) -> None:
        """
        Updates an icon by identifier so bindings survive local tab reordering.

        Args:
            identifier (str): Registered content identifier.
            icon (QIcon): Current themed icon.
        """

        self.setTabIcon(self.identifiers.index(identifier), icon)

    def __on_drag_started(self, index: int, drag: QDrag) -> None:
        """
        Resolves the bar's source index before the native drag loop starts.

        Args:
            index (int): Original tab index.
            drag (QDrag): Prepared native drag.
        """

        self.__drag_identifier = self.identifiers[index]
        self.drag_started.emit(self.__drag_identifier, drag)

    def __on_drag_finished(self, index: int, result: Qt.DropAction) -> None:
        """
        Announces completion after the bar's own cleanup.

        Args:
            index (int): Original tab index.
            result (Qt.DropAction): Native drag result.
        """

        identifier: Optional[str] = self.__drag_identifier
        self.__drag_identifier = None
        if identifier is not None:
            self.drag_finished.emit(identifier, result)

    def __on_close_requested(self, index: int) -> None:
        """
        Resolves a tab close action to a hide request.

        Args:
            index (int): Tab index.
        """

        self.hide_requested.emit(self.identifiers[index])
