"""
Copyright (c) Cutleast
"""

import logging
from collections.abc import Callable, Hashable
from typing import Any, Optional, override

from PySide6.QtCore import (
    QAbstractListModel,
    QByteArray,
    QMimeData,
    QModelIndex,
    QPersistentModelIndex,
    Qt,
    Signal,
)
from PySide6.QtGui import QIcon, QPixmap


class ThumbnailListModel[T](QAbstractListModel):
    """
    List model for items with rendered thumbnails.

    Thumbnails are rendered lazily (only for rows the view actually paints) and cached
    per item. A thumbnail is only rendered again when the cache key of its item
    changed or when it was invalidated explicitly, so lists with thousands of items
    stay fast.

    The model never reorders its items itself: drag and drop emits `items_moved` and
    the owner decides how to apply the new order (e.g. as an undoable command).
    """

    log: logging.Logger = logging.getLogger("ThumbnailListModel")

    MIME_TYPE: str = "application/x-cutleast-thumbnail-rows"
    """Drag and drop format used to reorder items."""

    items_moved = Signal(list, int)
    """
    This signal is emitted when items were dropped at another position.

    Args:
        list[T]: The moved items in their current order.
        int: Target index in the list of all items without the moved items.
    """

    __items: list[T]
    __visible: list[T]
    __text_getter: Callable[[T], str]
    __id_getter: Callable[[T], Hashable]
    __renderer: Callable[[T, int], QPixmap]
    __cache_key_getter: Callable[[T], Hashable]
    __tooltip_getter: Optional[Callable[[T], str]]
    __predicate: Callable[[T], bool]
    __thumbnail_size: int
    __thumbnails: dict[Hashable, tuple[Hashable, QIcon]]
    __reorderable: bool

    def __init__(
        self,
        text_getter: Callable[[T], str],
        renderer: Callable[[T, int], QPixmap],
        id_getter: Callable[[T], Hashable] = id,
        cache_key_getter: Optional[Callable[[T], Hashable]] = None,
        tooltip_getter: Optional[Callable[[T], str]] = None,
        thumbnail_size: int = 96,
    ) -> None:
        """
        Args:
            text_getter (Callable[[T], str]): Returns the display text of an item.
            renderer (Callable[[T, int], QPixmap]):
                Renders the thumbnail of an item with the given edge length.
            id_getter (Callable[[T], Hashable], optional):
                Returns a stable identifier of an item. Defaults to `id`.
            cache_key_getter (Optional[Callable[[T], Hashable]], optional):
                Returns a value that changes whenever the thumbnail of an item has to
                be rendered again. Defaults to None (thumbnails are only rendered
                again after `invalidate()`).
            tooltip_getter (Optional[Callable[[T], str]], optional):
                Returns the tooltip of an item. Defaults to None.
            thumbnail_size (int, optional):
                Edge length of the rendered thumbnails in pixels. Defaults to 96.
        """

        super().__init__()

        self.__items = []
        self.__visible = []
        self.__text_getter = text_getter
        self.__id_getter = id_getter
        self.__renderer = renderer
        self.__cache_key_getter = cache_key_getter or (lambda _: None)
        self.__tooltip_getter = tooltip_getter
        self.__predicate = lambda _: True
        self.__thumbnail_size = thumbnail_size
        self.__thumbnails = {}
        self.__reorderable = True

    @property
    def items(self) -> list[T]:
        """All items (unfiltered)."""

        return list(self.__items)

    @property
    def visible_items(self) -> list[T]:
        """The items that pass the filter, in display order."""

        return list(self.__visible)

    @property
    def filtered(self) -> bool:
        """Whether a filter hides items (reordering is disabled while filtered)."""

        return len(self.__visible) != len(self.__items)

    @property
    def reorderable(self) -> bool:
        """Whether items can be reordered by drag and drop."""

        return self.__reorderable

    @reorderable.setter
    def reorderable(self, reorderable: bool) -> None:
        self.__reorderable = reorderable

    def set_items(self, items: list[T]) -> None:
        """
        Replaces all items. Cached thumbnails of items that still exist are kept.

        Args:
            items (list[T]): The new items.
        """

        self.__items = list(items)
        alive: set[Hashable] = {self.__id_getter(item) for item in self.__items}
        for item_id in list(self.__thumbnails):
            if item_id not in alive:
                del self.__thumbnails[item_id]
        self.__apply_filter()

    def set_filter(self, predicate: Callable[[T], bool]) -> None:
        """
        Sets the filter predicate and updates the visible rows.

        Args:
            predicate (Callable[[T], bool]): Returns whether an item is visible.
        """

        self.__predicate = predicate
        self.__apply_filter()

    def invalidate(self, item: Optional[T] = None) -> None:
        """
        Renders the thumbnail of an item (or of all items) again when it is painted
        the next time.

        Args:
            item (Optional[T], optional): Item or None for all items. Defaults to None.
        """

        if item is None:
            self.__thumbnails.clear()
            if self.__visible:
                self.dataChanged.emit(self.index(0), self.index(len(self.__visible) - 1))
            return

        self.__thumbnails.pop(self.__id_getter(item), None)
        row: int = self.row_of(item)
        if row >= 0:
            self.dataChanged.emit(self.index(row), self.index(row))

    def refresh_item(self, item: T) -> None:
        """
        Repaints the row of an item. Its thumbnail is only rendered again if its
        cache key changed.

        Args:
            item (T): Item.
        """

        row: int = self.row_of(item)
        if row >= 0:
            self.dataChanged.emit(self.index(row), self.index(row))

    def row_of(self, item: Optional[T]) -> int:
        """
        Returns the visible row of an item.

        Args:
            item (Optional[T]): Item.

        Returns:
            int: Row or -1 if the item is not visible.
        """

        if item is None:
            return -1

        item_id: Hashable = self.__id_getter(item)

        return next(
            (
                row
                for row, other in enumerate(self.__visible)
                if self.__id_getter(other) == item_id
            ),
            -1,
        )

    def item_at(self, row: int) -> Optional[T]:
        """
        Returns the item of a visible row.

        Args:
            row (int): Row.

        Returns:
            Optional[T]: Item or None if the row does not exist.
        """

        return self.__visible[row] if 0 <= row < len(self.__visible) else None

    def __apply_filter(self) -> None:
        self.beginResetModel()
        self.__visible = [item for item in self.__items if self.__predicate(item)]
        self.endResetModel()

    def __thumbnail(self, item: T) -> QIcon:
        item_id: Hashable = self.__id_getter(item)
        key: Hashable = self.__cache_key_getter(item)
        cached: Optional[tuple[Hashable, QIcon]] = self.__thumbnails.get(item_id)
        if cached is not None and cached[0] == key:
            return cached[1]

        try:
            pixmap: QPixmap = self.__renderer(item, self.__thumbnail_size)
        except Exception as ex:
            # A broken item shows an empty thumbnail instead of breaking the view.
            self.log.debug(f"Failed to render thumbnail: {ex}", exc_info=ex)
            pixmap = QPixmap(self.__thumbnail_size, self.__thumbnail_size)
            pixmap.fill(Qt.GlobalColor.transparent)

        icon = QIcon(pixmap)
        self.__thumbnails[item_id] = (key, icon)

        return icon

    @override
    def rowCount(
        self, parent: Optional[QModelIndex | QPersistentModelIndex] = None
    ) -> int:
        return 0 if parent is not None and parent.isValid() else len(self.__visible)

    @override
    def data(
        self,
        index: QModelIndex | QPersistentModelIndex,
        role: int = Qt.ItemDataRole.DisplayRole,
    ) -> Any:
        item: Optional[T] = self.item_at(index.row())
        if item is None:
            return None

        match role:
            case Qt.ItemDataRole.DisplayRole:
                return self.__text_getter(item)
            case Qt.ItemDataRole.DecorationRole:
                return self.__thumbnail(item)
            case Qt.ItemDataRole.ToolTipRole if self.__tooltip_getter is not None:
                return self.__tooltip_getter(item)

        return None

    @override
    def flags(self, index: QModelIndex | QPersistentModelIndex) -> Qt.ItemFlag:
        flags: Qt.ItemFlag = super().flags(index)
        if self.__reorderable and not self.filtered:
            if index.isValid():
                flags |= Qt.ItemFlag.ItemIsDragEnabled
            flags |= Qt.ItemFlag.ItemIsDropEnabled

        return flags

    @override
    def supportedDropActions(self) -> Qt.DropAction:
        return Qt.DropAction.MoveAction

    @override
    def mimeTypes(self) -> list[str]:
        return [ThumbnailListModel.MIME_TYPE]

    @override
    def mimeData(self, indexes: list[QModelIndex]) -> QMimeData:
        rows: str = ",".join(str(index.row()) for index in indexes if index.isValid())
        mime = QMimeData()
        mime.setData(ThumbnailListModel.MIME_TYPE, QByteArray(rows.encode("utf-8")))

        return mime

    @override
    def dropMimeData(
        self,
        data: QMimeData,
        action: Qt.DropAction,
        row: int,
        column: int,
        parent: QModelIndex | QPersistentModelIndex,
    ) -> bool:
        if (
            not self.__reorderable
            or self.filtered
            or not data.hasFormat(ThumbnailListModel.MIME_TYPE)
        ):
            return False

        text: str = bytes(data.data(ThumbnailListModel.MIME_TYPE).data()).decode()
        rows: list[int] = sorted({int(value) for value in text.split(",") if value})
        moved: list[T] = [
            self.__visible[r] for r in rows if 0 <= r < len(self.__visible)
        ]
        if not moved:
            return False

        if row < 0:
            row = parent.row() if parent.isValid() else len(self.__visible)
        moved_ids: set[Hashable] = {self.__id_getter(item) for item in moved}
        target: int = sum(
            1 for item in self.__visible[:row] if self.__id_getter(item) not in moved_ids
        )
        self.items_moved.emit(moved, target)

        # The owner applies the new order; returning False keeps Qt from removing rows.
        return False
