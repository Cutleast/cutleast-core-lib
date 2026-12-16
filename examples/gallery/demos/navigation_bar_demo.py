"""
Copyright (c) Cutleast
"""

from typing import override

from PySide6.QtWidgets import QLabel

from cutleast_core_lib.ui.widgets.navigation_bar import NavigationBar

from .demo import Demo


class NavigationBarDemo(Demo):
    """
    Shows the navigation bar.
    """

    @override
    @classmethod
    def get_title(cls) -> str:
        return "NavigationBar"

    @override
    def _init_sections(self) -> None:
        bar = NavigationBar()
        bar.setFixedHeight(320)
        bar.addItem("mdi6.home", self.tr("Home"))
        group: NavigationBar.Group = bar.addGroup("mdi6.laptop", self.tr("System"))
        bar.addItem("mdi6.rocket-launch", self.tr("Startup"), group)
        bar.addItem("mdi6.volume-high", self.tr("Sound"), group)
        bar.addActionButton("mdi6.cog", self.tr("Settings"))

        label = QLabel(self.tr("Current index: {0}").format(0))
        bar.currentChanged.connect(
            lambda index: label.setText(self.tr("Current index: {0}").format(index))
        )
        self._add_row("NavigationBar", bar, label)
