"""
Copyright (c) Cutleast
"""

import shiboken6
from PySide6.QtCore import QCoreApplication, QEvent
from pytestqt.exceptions import capture_exceptions

from cutleast_core_lib.test.base_test import BaseTest
from cutleast_core_lib.ui.theme.manager import ThemeManager
from cutleast_core_lib.ui.widgets.timeline_view import TimelineView


class TestTimelineView(BaseTest):
    """
    Tests `ui.widgets.timeline_view.TimelineView`.
    """

    def test_theme_change_after_deletion(self, _theme_manager: ThemeManager) -> None:
        """
        Tests that a deleted view does not react to theme changes.

        Args:
            _theme_manager (ThemeManager): The theme manager.
        """

        # given
        view = TimelineView()
        view.deleteLater()
        QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete.value)
        assert not shiboken6.isValid(view)

        # when
        with capture_exceptions() as exceptions:
            _theme_manager.theme_changed.emit(_theme_manager.theme)

        # then
        assert exceptions == []
