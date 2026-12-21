"""
Copyright (c) Cutleast
"""

import shiboken6
from PySide6.QtCore import QCoreApplication, QEvent
from pytestqt.exceptions import capture_exceptions
from pytestqt.qtbot import QtBot

from cutleast_core_lib.test.base_test import BaseTest
from cutleast_core_lib.ui.theme.manager import ThemeManager
from cutleast_core_lib.ui.widgets.hex_view import HexView


class TestHexView(BaseTest):
    """
    Tests `ui.widgets.hex_view.HexView`.
    """

    def test_theme_change_after_deletion(self, _theme_manager: ThemeManager) -> None:
        """
        Tests that a deleted view does not react to theme changes.

        Args:
            _theme_manager (ThemeManager): The theme manager.
        """

        # given
        view = HexView()
        view.deleteLater()
        QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete.value)
        assert not shiboken6.isValid(view)

        # when
        with capture_exceptions() as exceptions:
            _theme_manager.theme_changed.emit(_theme_manager.theme)

        # then
        assert exceptions == []

    def test_monospace_font(self, qtbot: QtBot, _theme_manager: ThemeManager) -> None:
        """
        Tests that the style gives the view the monospace font of the theme.

        Args:
            qtbot (QtBot): The Qt bot.
            _theme_manager (ThemeManager): The theme manager.
        """

        # when
        view = HexView()
        qtbot.addWidget(view)
        view.show()

        # then
        family: str = _theme_manager.theme.texts.monospace.family
        assert view.font().family() == family.split(",")[0].strip("'\" ")
