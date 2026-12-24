"""
Copyright (c) Cutleast
"""

from collections.abc import Generator

import pytest
from PySide6.QtCore import QRect
from PySide6.QtWidgets import QLabel, QLineEdit, QPushButton, QWidget
from pytestqt.qtbot import QtBot

from cutleast_core_lib.test.base_test import BaseTest
from cutleast_core_lib.ui.widgets.form_grid_layout import FormGridLayout


class TestFormGridLayout(BaseTest):
    """
    Tests `ui.widgets.form_grid_layout.FormGridLayout`.
    """

    @pytest.fixture
    def layout(self, qtbot: QtBot) -> Generator[FormGridLayout]:
        """
        Yields:
            Generator[FormGridLayout]: The empty layout of a visible widget.
        """

        widget = QWidget()
        qtbot.addWidget(widget)
        widget.resize(400, 300)
        layout = FormGridLayout(widget)
        widget.show()

        yield layout

    @staticmethod
    def get_texts(layout: FormGridLayout) -> list[str]:
        """
        Args:
            layout (FormGridLayout): The layout.

        Returns:
            list[str]: The texts of the first column from top to bottom.
        """

        texts: list[str] = []
        for row in range(layout.rowCount()):
            item = layout.itemAtPosition(row, 0)
            widget = item.widget() if item is not None else None
            if isinstance(widget, (QLabel, QPushButton)):
                texts.append(widget.text())

        return texts

    def test_equal_columns(self, layout: FormGridLayout) -> None:
        """
        Tests that the columns have the same width regardless of their content.
        """

        # when
        layout.addRow(
            "A very long text that does not fit in half of the width", QLabel()
        )
        layout.addRow("", QLineEdit())
        layout.addRow(QPushButton("Button"))
        layout.activate()

        # then
        label_rect: QRect = layout.cellRect(0, 0)
        field_rect: QRect = layout.cellRect(0, 1)
        assert abs(label_rect.width() - field_rect.width()) <= 1
        button_item = layout.itemAtPosition(2, 0)
        assert button_item is layout.itemAtPosition(2, 1)

    def test_insert_row(self, layout: FormGridLayout) -> None:
        """
        Tests that the following rows are moved and keep their fields.
        """

        # given
        fields: list[QLineEdit] = [QLineEdit() for _ in range(4)]
        layout.addRow("A", fields[0])
        layout.addRow("B", fields[1])
        layout.addRow(QPushButton("Button"))

        # when
        layout.insertRow(1, "C", fields[2])
        layout.insertRow(99, "D", fields[3])

        # then
        assert TestFormGridLayout.get_texts(layout) == ["A", "C", "B", "Button", "D"]
        for row, field in ((0, 0), (1, 2), (2, 1), (4, 3)):
            item = layout.itemAtPosition(row, 1)
            assert item is not None
            assert item.widget() is fields[field]
        assert layout.count() == 9

    def test_set_row_visible(self, layout: FormGridLayout, qtbot: QtBot) -> None:
        """
        Tests that a hidden row stays hidden and does not take up any space.
        """

        # given
        fields: list[QLineEdit] = [QLineEdit() for _ in range(3)]
        layout.addRow("A", fields[0])
        layout.addRow("B", fields[1])
        # Qt shows added widgets with the next event.
        qtbot.waitUntil(fields[1].isVisible)
        height: int = layout.sizeHint().height()

        # when
        layout.setRowVisible(0, False)
        layout.insertRow(0, "C", fields[2])
        qtbot.waitUntil(fields[2].isVisible)

        # then
        assert not fields[0].isVisible()
        assert fields[1].isVisible()
        assert layout.sizeHint().height() == height

        # when
        layout.setRowVisible(1, True)

        # then
        assert fields[0].isVisible()
        assert layout.sizeHint().height() > height
