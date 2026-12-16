"""
Copyright (c) Cutleast
"""

from collections.abc import Generator

import pytest
import shiboken6
from PySide6.QtCore import QCoreApplication, QEvent
from pytestqt.exceptions import capture_exceptions

from cutleast_core_lib.core.alerts.alert import Alert
from cutleast_core_lib.core.alerts.manager import AlertManager
from cutleast_core_lib.test.base_test import BaseTest
from cutleast_core_lib.test.utils import Utils
from cutleast_core_lib.ui.alerts.button import AlertButton
from cutleast_core_lib.ui.theme.manager import ThemeManager


class TestAlertButton(BaseTest):
    """
    Tests `ui.alerts.button.AlertButton`.
    """

    @pytest.fixture
    def alert_manager(self, _theme_manager: ThemeManager) -> Generator[AlertManager]:
        """
        Provides the alert manager that is required by the button.

        Args:
            _theme_manager (ThemeManager): The theme manager required by the button.

        Yields:
            AlertManager: The alert manager.
        """

        yield AlertManager()

        Utils.reset_singleton(AlertManager)

    def test_signals_after_deletion(
        self, alert_manager: AlertManager, _theme_manager: ThemeManager
    ) -> None:
        """
        Tests that a deleted button does not react to new alerts and theme changes.

        Args:
            alert_manager (AlertManager): The alert manager.
            _theme_manager (ThemeManager): The theme manager.
        """

        # given
        button = AlertButton()
        button.deleteLater()
        QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete.value)
        assert not shiboken6.isValid(button)
        alert = Alert(severity=Alert.Severity.Notice, title="Test", details="")

        # when
        with capture_exceptions() as exceptions:
            alert_manager.add_alert(alert)
            alert_manager.remove_alert(alert)
            _theme_manager.theme_changed.emit(_theme_manager.theme)

        # then
        assert exceptions == []
