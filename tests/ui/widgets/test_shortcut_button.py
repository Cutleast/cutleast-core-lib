"""
Copyright (c) Cutleast
"""

import pytest
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QLabel
from pytestqt.qtbot import QtBot

from cutleast_core_lib.test.base_test import BaseTest
from cutleast_core_lib.ui.theme.manager import ThemeManager
from cutleast_core_lib.ui.utilities.icon_provider import IconProvider
from cutleast_core_lib.ui.widgets.shortcut_button import ShortcutButton


class TestShortcutButton(BaseTest):
    """
    Tests `ui.widgets.shortcut_button.ShortcutButton`.
    """

    @pytest.fixture
    def widget(self, qtbot: QtBot, _theme_manager: ThemeManager) -> ShortcutButton:
        """
        Fixture to create and provide a ShortcutButton instance for tests.
        """

        button = ShortcutButton("Search", "Ctrl+K")
        qtbot.addWidget(button)
        button.show()
        return button

    def test_initial_state(self, widget: ShortcutButton) -> None:
        """
        Test that the text and the shortcut are shown and the icon is hidden.
        """

        assert widget.text() == "Search"
        assert widget.shortcutText() == "Ctrl+K"
        assert widget.icon().isNull()
        assert widget.property("has_icon") is False
        assert widget.sizeHint().width() > 0

    def test_icon(self, widget: ShortcutButton) -> None:
        """
        Test that setting an icon shows it.
        """

        # given
        icon: QIcon = IconProvider.get_qta_icon("mdi6.magnify")
        label = widget.findChild(QLabel, "icon_label")
        assert label is not None

        # when
        widget.setIcon(icon)

        # then
        assert not label.isHidden()
        assert widget.property("has_icon") is True

    def test_click_on_label(self, widget: ShortcutButton, qtbot: QtBot) -> None:
        """
        Test that clicks on the labels reach the button.
        """

        with qtbot.waitSignal(widget.clicked):
            qtbot.mouseClick(
                widget, Qt.MouseButton.LeftButton, pos=widget.rect().center()
            )
