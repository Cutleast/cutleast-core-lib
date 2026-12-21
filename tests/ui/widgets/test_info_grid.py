"""
Copyright (c) Cutleast
"""

import pytest
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel
from pytestqt.qtbot import QtBot

from cutleast_core_lib.test.base_test import BaseTest
from cutleast_core_lib.ui.theme.manager import ThemeManager
from cutleast_core_lib.ui.widgets.info_grid import InfoGrid


class TestInfoGrid(BaseTest):
    """
    Tests `ui.widgets.info_grid.InfoGrid`.
    """

    @pytest.fixture
    def widget(self, qtbot: QtBot, _theme_manager: ThemeManager) -> InfoGrid:
        """
        Fixture to create and provide an InfoGrid instance for tests.
        """

        grid = InfoGrid()
        qtbot.addWidget(grid)
        grid.show()
        return grid

    def test_value_is_selectable(self, widget: InfoGrid) -> None:
        """
        Test that values can be selected and show the text cursor.
        """

        # when
        value: QLabel = widget.addRow("Size", "12 KB")

        # then
        assert value.text() == "12 KB"
        assert (
            value.textInteractionFlags() & Qt.TextInteractionFlag.TextSelectableByMouse
        )
        assert value.cursor().shape() == Qt.CursorShape.IBeamCursor
