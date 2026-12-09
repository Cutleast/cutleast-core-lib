"""
Copyright (c) Cutleast
"""

from dataclasses import dataclass, field

import pytest
from PySide6.QtCore import QMimeData, QModelIndex, Qt
from PySide6.QtGui import QColor, QPixmap
from PySide6.QtWidgets import QComboBox
from pytestqt.qtbot import QtBot

from cutleast_core_lib.test.base_test import BaseTest
from cutleast_core_lib.ui.widgets.thumbnail_grid import ThumbnailGrid


@dataclass
class Item:
    """
    Test item with a color thumbnail.
    """

    name: str
    color: str
    tags: list[str] = field(default_factory=list)


class TestThumbnailGrid(BaseTest):
    """
    Tests `ui.widgets.thumbnail_grid.ThumbnailGrid` and its `ThumbnailListModel`.
    """

    @pytest.fixture
    def items(self) -> list[Item]:
        """
        Creates three test items.

        Returns:
            list[Item]: Test items.
        """

        return [
            Item("apple", "#ff0000", ["fruit"]),
            Item("banana", "#ffff00", ["fruit"]),
            Item("carrot", "#ff8000", ["vegetable"]),
        ]

    @pytest.fixture
    def grid(self, qtbot: QtBot, items: list[Item]) -> ThumbnailGrid[Item]:
        """
        Creates a displayed grid with the test items and a tag filter.

        Args:
            qtbot (QtBot): Fixture for managing Qt widgets.
            items (list[Item]): Test items.

        Returns:
            ThumbnailGrid[Item]: Displayed grid.
        """

        self.render_count: int = 0

        def render(item: Item, size: int) -> QPixmap:
            self.render_count += 1
            pixmap = QPixmap(size, size)
            pixmap.fill(QColor(item.color))
            return pixmap

        grid: ThumbnailGrid[Item] = ThumbnailGrid(
            text_getter=lambda item: item.name,
            renderer=render,
            matcher=lambda item, text, filters: (
                text.lower() in item.name
                and filters.get("tag", item.tags[0]) in item.tags
            ),
            id_getter=lambda item: item.name,
            cache_key_getter=lambda item: item.color,
            thumbnail_size=32,
        )
        grid.add_filter("tag", "All tags")
        grid.set_filter_values("tag", ["fruit", "vegetable"])
        grid.set_items(items)
        grid.resize(300, 400)
        qtbot.addWidget(grid)
        grid.show()
        qtbot.waitExposed(grid)

        return grid

    def test_filter_and_search(self, grid: ThumbnailGrid[Item]) -> None:
        """
        Tests that the search text and the filter dropdowns reach the matcher.
        """

        # when
        grid.search_bar.setText("an")
        grid.search_bar.searchChanged.emit("an", False)

        # then
        assert [item.name for item in grid.model.visible_items] == ["banana"]

        # when
        grid.search_bar.setText("")
        grid.search_bar.searchChanged.emit("", False)

        # then
        assert len(grid.model.visible_items) == 3
        assert grid.filter_values() == {}

    def test_tag_filter(self, grid: ThumbnailGrid[Item]) -> None:
        """
        Tests that selecting a filter value hides other items and disables reordering.
        """

        # given
        box: QComboBox = grid.findChildren(QComboBox)[0]

        # when
        box.setCurrentIndex(box.findData("vegetable"))

        # then
        assert grid.filter_values() == {"tag": "vegetable"}
        assert [item.name for item in grid.model.visible_items] == ["carrot"]
        assert grid.model.filtered
        index = grid.model.index(0)
        assert not grid.model.flags(index) & Qt.ItemFlag.ItemIsDragEnabled

    def test_thumbnails_are_cached(
        self, grid: ThumbnailGrid[Item], items: list[Item]
    ) -> None:
        """
        Tests that thumbnails are only rendered again when the cache key changed.
        """

        # given
        model = grid.model
        for row in range(model.rowCount()):
            model.data(model.index(row), Qt.ItemDataRole.DecorationRole)
        rendered: int = self.render_count

        # when
        for row in range(model.rowCount()):
            model.data(model.index(row), Qt.ItemDataRole.DecorationRole)

        # then
        assert self.render_count == rendered

        # when
        items[0].color = "#00ff00"
        model.data(model.index(0), Qt.ItemDataRole.DecorationRole)

        # then
        assert self.render_count == rendered + 1

    def test_selection_survives_set_items(
        self, grid: ThumbnailGrid[Item], items: list[Item], qtbot: QtBot
    ) -> None:
        """
        Tests that selection and current item are kept when the items are replaced.
        """

        # given
        grid.set_selection([items[1], items[2]], items[2])

        # when
        grid.set_items(list(items))

        # then
        assert [item.name for item in grid.selected_items()] == ["banana", "carrot"]
        current = grid.current_item()
        assert current is not None and current.name == "carrot"

    def test_current_signal(
        self, grid: ThumbnailGrid[Item], items: list[Item], qtbot: QtBot
    ) -> None:
        """
        Tests that clicking an item emits the current and selection signals.
        """

        # given
        rect = grid.view.visualRect(grid.model.index(1))

        # when
        with qtbot.waitSignal(grid.current_changed) as blocker:
            qtbot.mouseClick(
                grid.view.viewport(), Qt.MouseButton.LeftButton, pos=rect.center()
            )

        # then
        assert blocker.args is not None
        assert blocker.args[0].name == "banana"
        assert [item.name for item in grid.selected_items()] == ["banana"]

    def test_drop_reports_move(self, grid: ThumbnailGrid[Item], qtbot: QtBot) -> None:
        """
        Tests that dropping rows emits `items_moved` instead of moving rows itself.
        """

        # given
        model = grid.model
        mime: QMimeData = model.mimeData([model.index(0)])

        # when
        with qtbot.waitSignal(grid.items_moved) as blocker:
            model.dropMimeData(mime, Qt.DropAction.MoveAction, 3, 0, QModelIndex())

        # then
        assert blocker.args is not None
        moved, target = blocker.args
        assert [item.name for item in moved] == ["apple"]
        assert target == 2
        assert [item.name for item in model.visible_items] == [
            "apple",
            "banana",
            "carrot",
        ]

    def test_grid_toggle(self, grid: ThumbnailGrid[Item]) -> None:
        """
        Tests switching between grid and list mode.
        """

        # when
        grid.set_grid_mode(False)

        # then
        assert not grid.grid_mode
        assert grid.view.iconSize().width() == ThumbnailGrid.LIST_ICON_SIZE

        # when
        grid.set_grid_mode(True)

        # then
        assert grid.grid_mode
