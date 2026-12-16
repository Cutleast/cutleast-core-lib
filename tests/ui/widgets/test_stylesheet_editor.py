"""
Copyright (c) Cutleast
"""

from collections.abc import Generator
from pathlib import Path

import pytest
import shiboken6
from PySide6.QtCore import QCoreApplication, QEvent
from pytestqt.exceptions import capture_exceptions

from cutleast_core_lib.test.base_test import BaseTest
from cutleast_core_lib.test.utils import Utils
from cutleast_core_lib.ui.theme.manager import ThemeManager
from cutleast_core_lib.ui.utilities.state_manager import WidgetStateManager
from cutleast_core_lib.ui.widgets.stylesheet_editor import StylesheetEditorWidget


class TestStylesheetEditorWidget(BaseTest):
    """
    Tests `ui.widgets.stylesheet_editor.StylesheetEditorWidget`.
    """

    @pytest.fixture(autouse=True)
    def widget_state_manager(self, tmp_path: Path) -> Generator[WidgetStateManager]:
        """
        Provides a widget state manager, which is required by the editor.

        Args:
            tmp_path (Path): The temporary folder of the test.

        Yields:
            WidgetStateManager: The widget state manager.
        """

        yield WidgetStateManager(tmp_path)

        Utils.reset_singleton(WidgetStateManager)

    def test_theme_change_after_deletion(self, _theme_manager: ThemeManager) -> None:
        """
        Tests that a deleted editor does not react to theme changes.

        Args:
            _theme_manager (ThemeManager): The theme manager.
        """

        # given
        editor = StylesheetEditorWidget()
        editor.deleteLater()
        QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete.value)
        assert not shiboken6.isValid(editor)

        # when
        with capture_exceptions() as exceptions:
            _theme_manager.theme_changed.emit(_theme_manager.theme)

        # then
        assert exceptions == []
