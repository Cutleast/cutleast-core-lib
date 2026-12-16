"""
Copyright (c) Cutleast
"""

import pytest
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from pytestqt.qtbot import QtBot

from cutleast_core_lib.test.base_test import BaseTest
from cutleast_core_lib.ui.theme.manager import ThemeManager
from cutleast_core_lib.ui.widgets.toggle_switch import ToggleSwitch


class TestToggleSwitch(BaseTest):
    """
    Tests `ui.widgets.toggle_switch.ToggleSwitch`.
    """

    @pytest.fixture
    def widget(self, qtbot: QtBot, _theme_manager: ThemeManager) -> ToggleSwitch:
        """
        Fixture to create and provide a ToggleSwitch instance for tests.
        """

        switch = ToggleSwitch()
        qtbot.addWidget(switch)
        switch.show()
        return switch

    def test_toggle(self, widget: ToggleSwitch, qtbot: QtBot) -> None:
        """
        Test that the switch can be toggled with the mouse and the keyboard.
        """

        # when
        with qtbot.waitSignal(widget.toggled):
            qtbot.mouseClick(widget, Qt.MouseButton.LeftButton)

        # then
        assert widget.isChecked()

        # when
        qtbot.keyClick(widget, Qt.Key.Key_Space)

        # then
        assert not widget.isChecked()

    def test_colors(self, qtbot: QtBot, _theme_manager: ThemeManager) -> None:
        """
        Test that the switch uses the colors of check boxes.
        """

        # given
        theme = _theme_manager.theme
        switch = ToggleSwitch()
        qtbot.addWidget(switch)
        switch.resize(switch.sizeHint())

        def get_center_color() -> QColor:
            return switch.grab().toImage().pixelColor(switch.rect().center())

        # then
        assert get_center_color() == QColor(theme.resolve(theme.colors.surface))

        # when
        switch.setChecked(True)

        # then
        assert get_center_color() == QColor(theme.resolve(theme.meta.checked_bg))
