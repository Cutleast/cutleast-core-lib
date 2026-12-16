"""
Copyright (c) Cutleast
"""

from typing import override

from PySide6.QtWidgets import QLabel

from cutleast_core_lib.ui.widgets.segmented_control import SegmentedControl

from .demo import Demo


class SegmentedControlDemo(Demo):
    """
    Shows mutually exclusive options.
    """

    @override
    @classmethod
    def get_title(cls) -> str:
        return "SegmentedControl"

    @override
    def _init_sections(self) -> None:
        control = SegmentedControl([self.tr("Folder"), self.tr("Archive"), "URL"])

        label = QLabel(self.tr("Current index: {0}").format(0))
        control.currentChanged.connect(
            lambda index: label.setText(self.tr("Current index: {0}").format(index))
        )
        self._add_row("SegmentedControl", control, label)
