"""
Copyright (c) Cutleast
"""

from typing import override

from PySide6.QtWidgets import QApplication, QPushButton

from cutleast_core_lib.core.alerts.alert import Alert
from cutleast_core_lib.core.alerts.manager import AlertManager
from cutleast_core_lib.ui.alerts.button import AlertButton
from cutleast_core_lib.ui.alerts.widget import AlertWidget

from .demo import Demo


class AlertsDemo(Demo):
    """
    Shows alerts.
    """

    @override
    @classmethod
    def get_title(cls) -> str:
        return QApplication.translate("AlertsDemo", "Alerts")

    @override
    def _init_sections(self) -> None:
        buttons: list[QPushButton] = []
        for severity in Alert.Severity:
            button = QPushButton(
                self.tr("Add {0}").format(severity.get_localized_name())
            )
            button.clicked.connect(
                lambda _, severity=severity: self.__add_alert(severity)
            )
            buttons.append(button)
        self._add_row("AlertButton", AlertButton(), *buttons)

        alert_widget = AlertWidget()
        alert_widget.setFixedHeight(400)
        self._add_section("AlertWidget", alert_widget)

    def __add_alert(self, severity: Alert.Severity) -> None:
        """
        Adds an example alert.

        Args:
            severity (Alert.Severity): Severity of the alert.
        """

        AlertManager.get().add_alert(
            Alert(
                severity=severity,
                title=self.tr("This is an example."),
                details=self.tr("The details can have\nmultiple lines."),
            )
        )
