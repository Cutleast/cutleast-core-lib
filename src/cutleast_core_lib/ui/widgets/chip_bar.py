"""
Copyright (c) Cutleast
"""

from typing import Optional

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QButtonGroup, QHBoxLayout, QPushButton, QWidget


class ChipBar(QWidget):
    """
    Row of exclusive filter chips with optional counts, e.g. "All 1284",
    "Conflicts 37".

    Styled through the `chip_bar` object name and the `chip` property of the chips.
    """

    currentChanged = Signal(int)
    """
    Signal emitted when the user selects another chip.

    Args:
        int: Index of the selected chip.
    """

    __chips: list[QPushButton]
    __texts: list[str]
    __group: QButtonGroup
    __hlayout: QHBoxLayout

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        """
        Args:
            parent (Optional[QWidget], optional): Parent widget. Defaults to None.
        """

        super().__init__(parent)

        self.__chips = []
        self.__texts = []
        self.setObjectName("chip_bar")

        self.__hlayout = QHBoxLayout(self)
        self.__hlayout.setContentsMargins(0, 0, 0, 0)
        self.__hlayout.setSpacing(6)
        self.__hlayout.addStretch()

        self.__group = QButtonGroup(self)
        self.__group.setExclusive(True)
        self.__group.idClicked.connect(self.currentChanged.emit)

    def addChip(self, text: str, count: Optional[int] = None) -> int:
        """
        Adds a chip.

        Args:
            text (str): Label of the chip.
            count (Optional[int], optional): Number shown after the label. Defaults
                to None.

        Returns:
            int: Index of the chip.
        """

        chip = QPushButton()
        chip.setProperty("chip", True)
        chip.setCheckable(True)
        chip.setCursor(Qt.CursorShape.PointingHandCursor)
        index: int = len(self.__chips)
        self.__group.addButton(chip, index)
        self.__hlayout.insertWidget(index, chip)
        self.__chips.append(chip)
        self.__texts.append(text)
        self.setCount(index, count)
        if index == 0:
            chip.setChecked(True)

        return index

    def setCount(self, index: int, count: Optional[int]) -> None:
        """
        Updates the number of a chip.

        Args:
            index (int): Index of the chip.
            count (Optional[int]): The number, or None to show only the label.
        """

        text: str = self.__texts[index]
        self.__chips[index].setText(text if count is None else f"{text}  {count}")

    def currentIndex(self) -> int:
        """
        Returns:
            int: Index of the selected chip.
        """

        return self.__group.checkedId()

    def setCurrentIndex(self, index: int) -> None:
        """
        Selects a chip without emitting `currentChanged`.

        Args:
            index (int): Index of the chip.
        """

        if 0 <= index < len(self.__chips):
            self.__chips[index].setChecked(True)
