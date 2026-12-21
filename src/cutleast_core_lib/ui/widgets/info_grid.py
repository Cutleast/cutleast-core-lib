"""
Copyright (c) Cutleast
"""

from typing import Optional

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QGridLayout, QLabel, QVBoxLayout, QWidget


class InfoGrid(QWidget):
    """
    Read-only list of labelled values, e.g. the properties of a selected element.
    Labels are secondary text; values are selectable and may be monospace or
    accented. In stacked mode each label is shown above its value.

    Styled through the `info_grid` object name and the `info_label`, `info_value`,
    `monospace` and `accent` properties.
    """

    __stacked: bool
    __grid: QGridLayout
    __rows: int

    def __init__(self, stacked: bool = False, parent: Optional[QWidget] = None) -> None:
        """
        Args:
            stacked (bool, optional): Whether labels are shown above their values.
                Defaults to False.
            parent (Optional[QWidget], optional): Parent widget. Defaults to None.
        """

        super().__init__(parent)

        self.__stacked = stacked
        self.__rows = 0
        self.setObjectName("info_grid")

        vlayout = QVBoxLayout(self)
        vlayout.setContentsMargins(0, 0, 0, 0)
        self.__grid = QGridLayout()
        self.__grid.setHorizontalSpacing(16)
        self.__grid.setVerticalSpacing(4 if stacked else 8)
        self.__grid.setColumnStretch(1, 1)
        vlayout.addLayout(self.__grid)
        vlayout.addStretch()

    def addRow(
        self, label: str, value: str, monospace: bool = False, accent: bool = False
    ) -> QLabel:
        """
        Adds a labelled value.

        Args:
            label (str): The label.
            value (str): The value.
            monospace (bool, optional): Whether the value uses the monospace font.
                Defaults to False.
            accent (bool, optional): Whether the value uses the accent color.
                Defaults to False.

        Returns:
            QLabel: The value label, e.g. to update it later.
        """

        label_widget = QLabel(label)
        label_widget.setProperty("info_label", True)
        label_widget.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)

        value_widget = QLabel(value)
        value_widget.setProperty("info_value", True)
        value_widget.setProperty("monospace", monospace)
        value_widget.setProperty("accent", accent)
        value_widget.setWordWrap(True)
        value_widget.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        value_widget.setCursor(Qt.CursorShape.IBeamCursor)

        if self.__stacked:
            self.__grid.addWidget(label_widget, self.__rows, 0, 1, 2)
            self.__grid.addWidget(value_widget, self.__rows + 1, 0, 1, 2)
            self.__rows += 2
        else:
            self.__grid.addWidget(label_widget, self.__rows, 0)
            self.__grid.addWidget(value_widget, self.__rows, 1)
            self.__rows += 1

        return value_widget

    def clear(self) -> None:
        """
        Removes all rows.
        """

        while self.__grid.count():
            item = self.__grid.takeAt(0)
            widget: Optional[QWidget] = item.widget() if item is not None else None
            if widget is not None:
                widget.deleteLater()
        self.__rows = 0
