"""
Copyright (c) Cutleast
"""

from collections.abc import Callable, Hashable
from typing import Optional

from PySide6.QtCore import QItemSelectionModel, QModelIndex, QPoint, QSize, Qt, Signal
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QHBoxLayout,
    QListView,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from ...utilities.icon_provider import IconProvider
from ..icon_button import IconButton
from ..search_bar import SearchBar
from .thumbnail_list_model import ThumbnailListModel


class ThumbnailGrid[T](QWidget):
    """
    Searchable and filterable list of items with thumbnails that can be shown as a grid
    or as a list.

    Features:
    - lazily rendered and cached thumbnails (see `ThumbnailListModel`)
    - search bar and any number of filter dropdowns
    - grid and list view mode with a toggle button
    - multiple selection, a current item and a context menu signal
    - reordering by drag and drop (reported by `items_moved`, disabled while filtered)
    - a footer for custom buttons

    The search text and the selected filter values are passed to the match function,
    which decides whether an item is visible.

    Example:
        ```python
        grid = ThumbnailGrid[Image](
            text_getter=lambda image: image.name,
            renderer=lambda image, size: image.pixmap(size),
            matcher=lambda image, text, filters: text.lower() in image.name.lower(),
        )
        grid.add_filter("tag", "All tags")
        grid.set_filter_values("tag", ["holiday", "work"])
        grid.set_items(images)
        ```
    """

    GRID_ICON_SIZE: int = 56
    """Icon size in grid mode."""

    LIST_ICON_SIZE: int = 32
    """Icon size in list mode."""

    current_changed = Signal(object)
    """
    This signal is emitted when the current item changed.

    Args:
        Optional[T]: The current item.
    """

    selection_changed = Signal(list)
    """
    This signal is emitted when the selected items changed.

    Args:
        list[T]: The selected items in display order.
    """

    context_menu_requested = Signal(list, QPoint)
    """
    This signal is emitted when a context menu is requested.

    Args:
        list[T]: The selected items.
        QPoint: Global position of the request.
    """

    items_moved = Signal(list, int)
    """
    This signal is emitted when items were reordered by drag and drop.

    Args:
        list[T]: The moved items.
        int: Target index in the list of all items without the moved items.
    """

    __model: ThumbnailListModel[T]
    __matcher: Callable[[T, str, dict[str, str]], bool]
    __search_bar: SearchBar
    __filter_layout: QHBoxLayout
    __filters: dict[str, QComboBox]
    __view: QListView
    __footer: QHBoxLayout
    __view_toggle: QPushButton
    __updating: bool

    def __init__(
        self,
        text_getter: Callable[[T], str],
        renderer: Callable[[T, int], QPixmap],
        matcher: Optional[Callable[[T, str, dict[str, str]], bool]] = None,
        id_getter: Callable[[T], Hashable] = id,
        cache_key_getter: Optional[Callable[[T], Hashable]] = None,
        tooltip_getter: Optional[Callable[[T], str]] = None,
        thumbnail_size: int = 96,
        parent: Optional[QWidget] = None,
    ) -> None:
        """
        Args:
            text_getter (Callable[[T], str]): Returns the display text of an item.
            renderer (Callable[[T, int], QPixmap]):
                Renders the thumbnail of an item with the given edge length.
            matcher (Optional[Callable[[T, str, dict[str, str]], bool]], optional):
                Returns whether an item matches the search text and the selected
                filter values (filter name → value, empty values are omitted).
                Defaults to a case-insensitive search in the display text.
            id_getter (Callable[[T], Hashable], optional):
                Returns a stable identifier of an item. Defaults to `id`.
            cache_key_getter (Optional[Callable[[T], Hashable]], optional):
                Returns a value that changes when the thumbnail must be rendered again.
                Defaults to None.
            tooltip_getter (Optional[Callable[[T], str]], optional):
                Returns the tooltip of an item. Defaults to None.
            thumbnail_size (int, optional):
                Edge length of the rendered thumbnails. Defaults to 96.
            parent (Optional[QWidget], optional): Parent widget. Defaults to None.
        """

        super().__init__(parent)

        self.__model = ThumbnailListModel(
            text_getter,
            renderer,
            id_getter,
            cache_key_getter,
            tooltip_getter,
            thumbnail_size,
        )
        self.__matcher = matcher or (
            lambda item, text, _: text.lower() in text_getter(item).lower()
        )
        self.__filters = {}
        self.__updating = False

        self.__init_ui()

        self.__model.items_moved.connect(self.items_moved.emit)
        self.__view.selectionModel().selectionChanged.connect(
            self.__on_selection_changed
        )
        self.__view.selectionModel().currentChanged.connect(self.__on_current_changed)
        self.__view.customContextMenuRequested.connect(
            lambda pos: self.context_menu_requested.emit(
                self.selected_items(), self.__view.viewport().mapToGlobal(pos)
            )
        )
        self.__search_bar.searchChanged.connect(lambda *_: self.__apply_filter())

    def __init_ui(self) -> None:
        vlayout = QVBoxLayout(self)
        vlayout.setContentsMargins(0, 0, 0, 0)

        self.__search_bar = SearchBar()
        vlayout.addWidget(self.__search_bar)

        self.__filter_layout = QHBoxLayout()
        vlayout.addLayout(self.__filter_layout)

        self.__view = QListView()
        self.__view.setModel(self.__model)
        self.__view.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.__view.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.__view.setDefaultDropAction(Qt.DropAction.MoveAction)
        self.__view.setUniformItemSizes(True)
        vlayout.addWidget(self.__view, stretch=1)

        self.__footer = QHBoxLayout()
        vlayout.addLayout(self.__footer)
        self.__footer.addStretch()

        self.__view_toggle = IconButton()
        IconProvider.bind_qta_icon(
            self.__view_toggle, self.__view_toggle.setIcon, "mdi6.view-grid"
        )
        self.__view_toggle.setToolTip(self.tr("Toggle grid and list view"))
        self.__view_toggle.setCheckable(True)
        self.__view_toggle.setChecked(True)
        self.__view_toggle.toggled.connect(self.set_grid_mode)
        self.__footer.addWidget(self.__view_toggle)

        self.set_grid_mode(True)

    @property
    def model(self) -> ThumbnailListModel[T]:
        """The underlying list model."""

        return self.__model

    @property
    def view(self) -> QListView:
        """The list view."""

        return self.__view

    @property
    def search_bar(self) -> SearchBar:
        """The search bar."""

        return self.__search_bar

    @property
    def grid_mode(self) -> bool:
        """Whether the items are shown as a grid (else as a list)."""

        return self.__view.viewMode() == QListView.ViewMode.IconMode

    def set_grid_mode(self, grid: bool) -> None:
        """
        Shows the items as a grid or as a list.

        Args:
            grid (bool): Whether to show a grid.
        """

        if grid:
            size: int = ThumbnailGrid.GRID_ICON_SIZE
            self.__view.setViewMode(QListView.ViewMode.IconMode)
            self.__view.setIconSize(QSize(size, size))
            self.__view.setGridSize(QSize(size + 26, size + 28))
            self.__view.setResizeMode(QListView.ResizeMode.Adjust)
            self.__view.setWordWrap(True)
        else:
            size = ThumbnailGrid.LIST_ICON_SIZE
            self.__view.setViewMode(QListView.ViewMode.ListMode)
            self.__view.setIconSize(QSize(size, size))
            self.__view.setGridSize(QSize())
        # Switching the view mode resets these properties.
        self.__view.setMovement(QListView.Movement.Snap)
        self.__view.setDragDropMode(QAbstractItemView.DragDropMode.InternalMove)

        if self.__view_toggle.isChecked() != grid:
            self.__view_toggle.setChecked(grid)

    def set_search_placeholder(self, text: str) -> None:
        """
        Sets the placeholder text of the search bar.

        Args:
            text (str): Placeholder text.
        """

        self.__search_bar.setPlaceholderText(text)

    def add_filter(self, name: str, all_label: str, tooltip: str = "") -> QComboBox:
        """
        Adds a filter dropdown. Its first entry (`all_label`) disables the filter.

        Args:
            name (str): Key of the filter in the dictionary passed to the matcher.
            all_label (str): Text of the entry that shows all items.
            tooltip (str, optional): Tooltip of the dropdown. Defaults to "".

        Returns:
            QComboBox: The dropdown.
        """

        box = QComboBox()
        box.setToolTip(tooltip)
        box.addItem(all_label, "")
        box.currentIndexChanged.connect(lambda _: self.__apply_filter())
        self.__filters[name] = box
        self.__filter_layout.addWidget(box, stretch=1)

        return box

    def set_filter_values(self, name: str, values: list[str]) -> None:
        """
        Replaces the values of a filter dropdown, keeping the selected value if it
        still exists.

        Args:
            name (str): Name of the filter.
            values (list[str]): Selectable values.

        Raises:
            KeyError: There is no filter with that name.
        """

        box: QComboBox = self.__filters[name]
        current: str = box.currentData() or ""
        self.__updating = True
        while box.count() > 1:
            box.removeItem(1)
        for value in values:
            box.addItem(value, value)
        box.setCurrentIndex(max(0, box.findData(current)))
        self.__updating = False
        self.__apply_filter()

    def filter_values(self) -> dict[str, str]:
        """
        Returns the selected filter values.

        Returns:
            dict[str, str]: Values by filter name (filters showing all are omitted).
        """

        return {
            name: box.currentData()
            for name, box in self.__filters.items()
            if box.currentData()
        }

    def add_footer_button(
        self, icon: str, tooltip: str, slot: Callable[[], object]
    ) -> QPushButton:
        """
        Adds an icon button to the footer (left of the view toggle).

        Args:
            icon (str): qtawesome icon name.
            tooltip (str): Tooltip.
            slot (Callable[[], object]): Called when the button is clicked.

        Returns:
            QPushButton: The button.
        """

        button = IconButton()
        IconProvider.bind_qta_icon(button, button.setIcon, icon)
        button.setToolTip(tooltip)
        button.clicked.connect(lambda: slot())
        self.__footer.insertWidget(self.__footer.count() - 2, button)

        return button

    def set_items(self, items: list[T]) -> None:
        """
        Replaces the items and keeps the selection of items that still exist.

        Args:
            items (list[T]): Items.
        """

        current: Optional[T] = self.current_item()
        selected: list[T] = self.selected_items()
        self.__updating = True
        self.__model.set_items(items)
        self.__updating = False
        self.__apply_filter()
        self.set_selection(selected, current)

    def current_item(self) -> Optional[T]:
        """
        Returns the current item.

        Returns:
            Optional[T]: Current item or None.
        """

        return self.__model.item_at(self.__view.currentIndex().row())

    def selected_items(self) -> list[T]:
        """
        Returns the selected items in display order.

        Returns:
            list[T]: Selected items.
        """

        rows: list[int] = sorted(index.row() for index in self.__view.selectedIndexes())

        return [item for item in map(self.__model.item_at, rows) if item is not None]

    def set_selection(self, items: list[T], current: Optional[T] = None) -> None:
        """
        Selects items without emitting the change signals.

        Args:
            items (list[T]): Items to select.
            current (Optional[T], optional): Current item. Defaults to None.
        """

        self.__updating = True
        selection: QItemSelectionModel = self.__view.selectionModel()
        selection.clearSelection()
        for item in items:
            row: int = self.__model.row_of(item)
            if row >= 0:
                selection.select(
                    self.__model.index(row), QItemSelectionModel.SelectionFlag.Select
                )
        row = self.__model.row_of(current)
        if row >= 0:
            selection.setCurrentIndex(
                self.__model.index(row), QItemSelectionModel.SelectionFlag.Select
            )
            self.__view.scrollTo(self.__model.index(row))
        self.__updating = False

    def invalidate(self, item: Optional[T] = None) -> None:
        """
        Renders the thumbnail of an item (or of all items) again.

        Args:
            item (Optional[T], optional): Item or None for all. Defaults to None.
        """

        self.__model.invalidate(item)

    def refresh_item(self, item: T) -> None:
        """
        Repaints an item; its thumbnail is rendered again if its cache key changed.

        Args:
            item (T): Item.
        """

        self.__model.refresh_item(item)

    def __apply_filter(self) -> None:
        if self.__updating:
            return

        current: Optional[T] = self.current_item()
        selected: list[T] = self.selected_items()
        text: str = self.__search_bar.text()
        filters: dict[str, str] = self.filter_values()
        self.__updating = True
        self.__model.set_filter(lambda item: self.__matcher(item, text, filters))
        self.__updating = False
        self.set_selection(selected, current)

    def __on_selection_changed(self) -> None:
        if not self.__updating:
            self.selection_changed.emit(self.selected_items())

    def __on_current_changed(self, current: QModelIndex) -> None:
        if not self.__updating:
            self.current_changed.emit(self.__model.item_at(current.row()))
