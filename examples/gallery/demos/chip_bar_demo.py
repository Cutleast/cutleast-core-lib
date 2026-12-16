"""
Copyright (c) Cutleast
"""

from typing import override

from PySide6.QtWidgets import QLabel

from cutleast_core_lib.ui.widgets.chip_bar import ChipBar

from .demo import Demo


class ChipBarDemo(Demo):
    """
    Shows filter chips.
    """

    @override
    @classmethod
    def get_title(cls) -> str:
        return "ChipBar"

    @override
    def _init_sections(self) -> None:
        bar = ChipBar()
        bar.addChip(self.tr("All"), 1284)
        bar.addChip(self.tr("Conflicts"), 37)
        bar.addChip(self.tr("Without Count"))

        label = QLabel(self.tr("Current index: {0}").format(0))
        bar.currentChanged.connect(
            lambda index: label.setText(self.tr("Current index: {0}").format(index))
        )
        self._add_section("ChipBar", bar, label)
