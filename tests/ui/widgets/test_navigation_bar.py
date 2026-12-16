"""
Copyright (c) Cutleast
"""

import pytest
from PySide6.QtWidgets import QPushButton
from pytestqt.qtbot import QtBot

from cutleast_core_lib.test.base_test import BaseTest
from cutleast_core_lib.ui.theme.manager import ThemeManager
from cutleast_core_lib.ui.widgets.navigation_bar import NavigationBar


class TestNavigationBar(BaseTest):
    """
    Tests `ui.widgets.navigation_bar.NavigationBar`.
    """

    @pytest.fixture
    def widget(self, qtbot: QtBot, _theme_manager: ThemeManager) -> NavigationBar:
        """
        Fixture to create and provide a NavigationBar instance for tests.
        """

        bar = NavigationBar()
        qtbot.addWidget(bar)
        bar.show()
        return bar

    @staticmethod
    def get_checked(bar: NavigationBar) -> list[str]:
        """
        Args:
            bar (NavigationBar): The bar.

        Returns:
            list[str]: Labels of the checked items.
        """

        return [b.text() for b in bar.findChildren(QPushButton) if b.isChecked()]

    def test_first_item_is_current(self, widget: NavigationBar) -> None:
        """
        Test that the first item becomes the current one and others do not.
        """

        # then
        assert widget.currentIndex() == -1

        # when
        widget.addItem("mdi6.home", "Home")
        widget.addItem("mdi6.cog", "Other")

        # then
        assert widget.currentIndex() == 0
        assert self.get_checked(widget) == ["Home"]

    def test_item_in_collapsed_group(self, widget: NavigationBar) -> None:
        """
        Test that selecting an item expands its group and that a click on the current
        item keeps it selected.
        """

        # given
        widget.addItem("mdi6.home", "Home")
        group = widget.addGroup("mdi6.laptop", "System")
        index: int = widget.addItem("mdi6.cog", "Tool", group)
        group.setExpanded(False)
        changes: list[int] = []
        widget.currentChanged.connect(changes.append)

        # when
        widget.setCurrentIndex(index)

        # then
        assert group.isExpanded()
        assert self.get_checked(widget) == ["Tool"]

        # when
        next(b for b in widget.findChildren(QPushButton) if b.text() == "Tool").click()

        # then
        assert self.get_checked(widget) == ["Tool"]
        assert changes == [index]

    def test_action_button_does_not_change_item(self, widget: NavigationBar) -> None:
        """
        Test that action buttons are independent of the current item.
        """

        # given
        widget.addItem("mdi6.home", "Home")
        button: QPushButton = widget.addActionButton("mdi6.cog", "Settings")

        # when
        button.click()

        # then
        assert self.get_checked(widget) == ["Home"]
