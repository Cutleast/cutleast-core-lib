"""
Copyright (c) Cutleast
"""

from typing import override

from PySide6.QtWidgets import QLabel

from cutleast_core_lib.ui.widgets.activity_bar import ActivityBar

from .demo import Demo


class ActivityBarDemo(Demo):
    """
    Shows the activity bar.
    """

    @override
    @classmethod
    def get_title(cls) -> str:
        return "ActivityBar"

    @override
    def _init_sections(self) -> None:
        bar = ActivityBar()
        bar.setFixedHeight(320)
        bar.addItem("mdi6.folder", self.tr("Files"))
        bar.addItem("mdi6.magnify", self.tr("Search"))
        bar.addItem("mdi6.puzzle", self.tr("Plugins"))
        bar.addActionButton("mdi6.cog", self.tr("Settings"))

        label = QLabel(self.tr("Current index: {0}").format(0))
        bar.currentChanged.connect(
            lambda index: label.setText(self.tr("Current index: {0}").format(index))
        )
        self._add_row("ActivityBar", bar, label)
