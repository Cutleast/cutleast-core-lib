"""
Copyright (c) Cutleast
"""

from typing import override

from cutleast_core_lib.ui.widgets.info_grid import InfoGrid

from .demo import Demo


class InfoGridDemo(Demo):
    """
    Shows labelled values.
    """

    @override
    @classmethod
    def get_title(cls) -> str:
        return "InfoGrid"

    @override
    def _init_sections(self) -> None:
        self._add_section("InfoGrid", self.__create_grid(stacked=False))
        self._add_section(
            self.tr("InfoGrid (Stacked)"), self.__create_grid(stacked=True)
        )

    def __create_grid(self, stacked: bool) -> InfoGrid:
        """
        Creates a grid with example values.

        Args:
            stacked (bool): Whether the labels are above their values.

        Returns:
            InfoGrid: The grid.
        """

        grid = InfoGrid(stacked)
        grid.addRow(self.tr("Name:"), self.tr("Example"))
        grid.addRow(self.tr("Path:"), "C:\\Example\\file.txt", monospace=True)
        grid.addRow(self.tr("State:"), self.tr("Selected"), accent=True)

        return grid
