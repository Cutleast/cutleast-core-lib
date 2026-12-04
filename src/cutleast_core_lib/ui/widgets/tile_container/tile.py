"""
Copyright (c) Cutleast
"""

from typing import Optional

from cutleast_core_lib.core.utilities.typing_utils import AbstractBase
from PySide6.QtGui import QIcon


class Tile(AbstractBase):
    """
    Must be implemented by all QWidgets that may be used as a tile in the tile container
    widget.
    """

    def get_identifier(self) -> str:
        """
        Returns the stable, container-wide unique identifier.

        Returns:
            str: Nonempty identifier that remains constant after registration.
        """

        ...

    def get_title(self) -> str:
        """
        Returns the translated display title.

        Returns:
            str: Title used in tabs and visibility menus.
        """

        ...

    def get_icon(self) -> Optional[QIcon]:
        """
        Returns the optional display icon.

        Returns:
            Optional[QIcon]: Icon used in tabs and visibility menus.
        """

        ...
