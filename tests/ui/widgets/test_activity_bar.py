"""
Copyright (c) Cutleast
"""

import pytest
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication, QToolButton
from pytestqt.qtbot import QtBot

from cutleast_core_lib.test.base_test import BaseTest
from cutleast_core_lib.ui.theme.manager import ThemeManager
from cutleast_core_lib.ui.utilities.icon_provider import IconProvider
from cutleast_core_lib.ui.widgets.activity_bar import ActivityBar


class TestActivityBar(BaseTest):
    """
    Tests `ui.widgets.activity_bar.ActivityBar`.
    """

    @pytest.fixture
    def widget(self, qtbot: QtBot, _theme_manager: ThemeManager) -> ActivityBar:
        """
        Fixture to create and provide an ActivityBar instance for tests.
        """

        bar = ActivityBar()
        qtbot.addWidget(bar)
        bar.show()
        return bar

    def test_qta_icon_name(self, widget: ActivityBar) -> None:
        """
        Test that an item can be added with the name of a qtawesome icon.
        """

        # when
        index: int = widget.addItem("mdi6.folder", "Files")

        # then
        assert index == 0
        assert widget.count() == 1
        assert widget.currentIndex() == 0
        buttons = widget.findChildren(QToolButton)
        assert not buttons[0].icon().isNull()

    def test_icon_factory(self, widget: ActivityBar) -> None:
        """
        Test that items and action buttons take a function that creates the icon and
        that it is called again after a theme change.
        """

        # given
        calls: list[int] = []

        def factory() -> QIcon:
            calls.append(1)
            return IconProvider.get_qta_icon("mdi6.puzzle")

        # when
        widget.addItem(factory, "Plugins")
        button: QToolButton = widget.addActionButton(factory, "Settings")

        # then
        assert len(calls) == 2
        assert not button.icon().isNull()

        # when
        IconProvider.get().set_theme(ThemeManager.get().theme)

        # then
        assert len(calls) == 4

    def test_action_button_fits_into_bar(self, widget: ActivityBar) -> None:
        """
        Test that action buttons are not wider than the bar.
        """

        # given
        widget.setFixedHeight(320)
        widget.addItem("mdi6.folder", "Files")

        # when
        button: QToolButton = widget.addActionButton("mdi6.cog", "Settings")
        QApplication.processEvents()

        # then
        assert widget.rect().contains(button.geometry())
