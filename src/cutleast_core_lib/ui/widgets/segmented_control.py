"""
Copyright (c) Cutleast
"""

from collections.abc import Sequence
from typing import Optional

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QButtonGroup, QHBoxLayout, QPushButton, QWidget


class SegmentedControl(QWidget):
    """
    Group of mutually exclusive options in one framed row, e.g. "MO2 | Vortex |
    Folder | Archive" or "AS2 | P-code | Side by side".

    Styled through the `segmented_control` object name and the `segment` property
    of the options.
    """

    currentChanged = Signal(int)
    """
    Signal emitted when the user selects another option.

    Args:
        int: Index of the selected option.
    """

    __segments: list[QPushButton]
    __group: QButtonGroup

    def __init__(
        self, options: Sequence[str] = (), parent: Optional[QWidget] = None
    ) -> None:
        """
        Args:
            options (Sequence[str], optional): Labels of the options. Defaults to ().
            parent (Optional[QWidget], optional): Parent widget. Defaults to None.
        """

        super().__init__(parent)

        self.__segments = []
        self.setObjectName("segmented_control")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

        hlayout = QHBoxLayout(self)
        hlayout.setContentsMargins(4, 4, 4, 4)
        hlayout.setSpacing(4)

        self.__group = QButtonGroup(self)
        self.__group.setExclusive(True)
        self.__group.idClicked.connect(self.currentChanged.emit)

        for option in options:
            self.addOption(option)

    def addOption(self, text: str) -> int:
        """
        Adds an option.

        Args:
            text (str): Label of the option.

        Returns:
            int: Index of the option.
        """

        segment = QPushButton(text)
        segment.setProperty("segment", True)
        segment.setCheckable(True)
        segment.setCursor(Qt.CursorShape.PointingHandCursor)
        index: int = len(self.__segments)
        self.__group.addButton(segment, index)
        layout = self.layout()
        if layout is not None:
            layout.addWidget(segment)
        self.__segments.append(segment)
        if index == 0:
            segment.setChecked(True)

        return index

    def currentIndex(self) -> int:
        """
        Returns:
            int: Index of the selected option.
        """

        return self.__group.checkedId()

    def setCurrentIndex(self, index: int) -> None:
        """
        Selects an option without emitting `currentChanged`.

        Args:
            index (int): Index of the option.
        """

        if 0 <= index < len(self.__segments):
            self.__segments[index].setChecked(True)
