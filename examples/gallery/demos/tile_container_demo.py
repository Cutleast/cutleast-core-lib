"""
Copyright (c) Cutleast
"""

from typing import Optional, override

from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication, QLabel

from cutleast_core_lib.ui.widgets.tile_container.tile import Tile
from cutleast_core_lib.ui.widgets.tile_container.tile_container import TileContainer

from .demo import Demo


class TileContainerDemo(Demo):
    """
    Shows the tile container.
    """

    class LabelTile(QLabel, Tile):
        """
        Tile that shows its title.
        """

        @override
        def get_identifier(self) -> str:
            return self.text()

        @override
        def get_title(self) -> str:
            return self.text()

        @override
        def get_icon(self) -> Optional[QIcon]:
            return None

    @override
    @classmethod
    def get_title(cls) -> str:
        return QApplication.translate("TileContainerDemo", "Tile Container")

    @override
    def _init_sections(self) -> None:
        container = TileContainer()
        container.setFixedHeight(500)
        for title in (self.tr("Files"), self.tr("Preview"), self.tr("Log")):
            tile = TileContainerDemo.LabelTile(title)
            tile.setAlignment(Qt.AlignmentFlag.AlignCenter)
            container.addWidget(tile)

        self._add_section(self.tr("TileContainer (Drag a Tab to Split It)"), container)
