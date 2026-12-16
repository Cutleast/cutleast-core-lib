"""
Copyright (c) Cutleast
"""

from typing import override

from cutleast_core_lib.ui.widgets.toggle_switch import ToggleSwitch

from .demo import Demo


class ToggleSwitchDemo(Demo):
    """
    Shows switches.
    """

    @override
    @classmethod
    def get_title(cls) -> str:
        return "ToggleSwitch"

    @override
    def _init_sections(self) -> None:
        self._add_row("ToggleSwitch", *ToggleSwitchDemo.__create_switches(enabled=True))
        self._add_row(
            self.tr("Disabled"), *ToggleSwitchDemo.__create_switches(enabled=False)
        )

    @staticmethod
    def __create_switches(enabled: bool) -> list[ToggleSwitch]:
        """
        Creates a switch that is off and one that is on.

        Args:
            enabled (bool): Whether the switches are enabled.

        Returns:
            list[ToggleSwitch]: The switches.
        """

        switches: list[ToggleSwitch] = []
        for checked in (False, True):
            switch = ToggleSwitch()
            switch.setChecked(checked)
            switch.setEnabled(enabled)
            switches.append(switch)

        return switches
