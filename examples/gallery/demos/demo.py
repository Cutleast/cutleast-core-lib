"""
Copyright (c) Cutleast
"""

from abc import abstractmethod
from typing import override

from PySide6.QtWidgets import QBoxLayout, QGroupBox, QVBoxLayout, QWidget

from cutleast_core_lib.core.utilities.typing_utils import AbstractBase


class Demo(QWidget, AbstractBase):
    """
    Base class for the pages of the gallery. Subclasses in the modules of this package are
    shown automatically.
    """

    __vlayout: QVBoxLayout

    @override
    def __init__(self) -> None:
        super().__init__()

        self.__vlayout = QVBoxLayout(self)
        self.__vlayout.setContentsMargins(12, 0, 12, 12)
        self._init_sections()
        self.__vlayout.addStretch()

    @classmethod
    @abstractmethod
    def get_title(cls) -> str:
        """
        Returns:
            str: The localized title of the demo.
        """

    @abstractmethod
    def _init_sections(self) -> None:
        """
        Initializes the sections of the demo with `_add_section()`.
        """

    def _add_section(
        self,
        title: str,
        *widgets: QWidget,
        direction: QBoxLayout.Direction = QBoxLayout.Direction.TopToBottom,
    ) -> None:
        """
        Adds a section with widgets.

        Args:
            title (str): Title of the section, e.g. the name of the shown class.
            *widgets (QWidget): The widgets.
            direction (QBoxLayout.Direction, optional):
                The direction in which the widgets are arranged. Defaults to
                QBoxLayout.Direction.TopToBottom.
        """

        # A single ampersand would mark a keyboard shortcut.
        box = QGroupBox(title.replace("&", "&&"))
        layout = QBoxLayout(direction, box)
        for widget in widgets:
            layout.addWidget(widget)
        if direction == QBoxLayout.Direction.LeftToRight:
            layout.addStretch()

        self.__vlayout.addWidget(box)

    def _add_row(self, title: str, *widgets: QWidget) -> None:
        """
        Adds a section with widgets that are next to each other.

        Args:
            title (str): Title of the section, e.g. the name of the shown class.
            *widgets (QWidget): The widgets.
        """

        self._add_section(title, *widgets, direction=QBoxLayout.Direction.LeftToRight)
