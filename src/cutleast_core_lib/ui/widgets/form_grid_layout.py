"""
Copyright (c) Cutleast
"""

from typing import Optional, overload

from PySide6.QtWidgets import QGridLayout, QLabel, QWidget


class FormGridLayout(QGridLayout):
    """
    Layout for forms whose labels and fields have columns of equal width. This aligns the
    fields of separate forms with each other, unlike a `QFormLayout`, whose columns depend
    on the longest label.

    Rows should only be added with the methods of this class, which correspond to those of
    `QFormLayout`.
    """

    __rows: list[tuple[Optional[QLabel], QWidget]]

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        """
        Args:
            parent (Optional[QWidget], optional): Parent widget. Defaults to None.
        """

        super().__init__(parent)

        self.__rows = []

        self.setColumnStretch(0, 1)
        self.setColumnStretch(1, 1)

    @overload
    def addRow(self, label: str, field: QWidget, /) -> None: ...

    @overload
    def addRow(self, widget: QWidget, /) -> None: ...

    def addRow(
        self, label_or_widget: str | QWidget, field: Optional[QWidget] = None, /
    ) -> None:
        """
        Adds a row to the end of the form.

        Args:
            label_or_widget (str | QWidget):
                The text of the label, which can be empty, or a widget that spans both
                columns.
            field (Optional[QWidget], optional):
                The field that belongs to the label. Defaults to None.
        """

        self.__insert_row(len(self.__rows), label_or_widget, field)

    @overload
    def insertRow(self, row: int, label: str, field: QWidget, /) -> None: ...

    @overload
    def insertRow(self, row: int, widget: QWidget, /) -> None: ...

    def insertRow(
        self,
        row: int,
        label_or_widget: str | QWidget,
        field: Optional[QWidget] = None,
        /,
    ) -> None:
        """
        Inserts a row into the form.

        Args:
            row (int):
                The index of the new row. The row is added to the end if it is out of
                range.
            label_or_widget (str | QWidget):
                The text of the label, which can be empty, or a widget that spans both
                columns.
            field (Optional[QWidget], optional):
                The field that belongs to the label. Defaults to None.
        """

        if not 0 <= row <= len(self.__rows):
            row = len(self.__rows)

        self.__insert_row(row, label_or_widget, field)

    def setRowVisible(self, row: int, visible: bool) -> None:
        """
        Shows or hides a row. Hidden rows do not take up any space.

        Args:
            row (int): The index of the row.
            visible (bool): Whether the row should be visible.
        """

        for widget in self.__rows[row]:
            if widget is not None:
                widget.setVisible(visible)

    def __insert_row(
        self, row: int, label_or_widget: str | QWidget, field: Optional[QWidget]
    ) -> None:
        """
        Args:
            row (int): The index of the new row.
            label_or_widget (str | QWidget): The text of the label or the only widget.
            field (Optional[QWidget]): The field that belongs to the label.

        Raises:
            TypeError: If the arguments are neither a text and a field nor a widget.
        """

        label: Optional[QLabel] = None
        widget: QWidget
        if isinstance(label_or_widget, QWidget) and field is None:
            widget = label_or_widget
        elif isinstance(label_or_widget, str) and field is not None:
            widget = field
            label = QLabel(label_or_widget)
            # A long text must not widen the column.
            label.setWordWrap(True)
            label.setBuddy(field)
        else:
            raise TypeError("Expected either a text and a field or a single widget!")

        # A grid cannot insert rows, so all following ones have to be moved.
        for moved_row in self.__rows[row:]:
            for moved_widget in moved_row:
                if moved_widget is not None:
                    self.removeWidget(moved_widget)

        self.__rows.insert(row, (label, widget))
        for index in range(row, len(self.__rows)):
            self.__place_row(index)

    def __place_row(self, row: int) -> None:
        """
        Adds the widgets of a row to the grid.

        Args:
            row (int): The index of the row.
        """

        label: Optional[QLabel]
        widget: QWidget
        label, widget = self.__rows[row]

        if label is None:
            self.addWidget(widget, row, 0, 1, 2)
        else:
            self.addWidget(label, row, 0)
            self.addWidget(widget, row, 1)
