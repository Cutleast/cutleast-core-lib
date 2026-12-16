"""
Copyright (c) Cutleast
"""

from pathlib import Path
from typing import override

from PySide6.QtWidgets import QApplication, QLineEdit

from cutleast_core_lib.ui.widgets.browse_edit import BrowseLineEdit
from cutleast_core_lib.ui.widgets.color_edit import ColorLineEdit
from cutleast_core_lib.ui.widgets.key_edit import KeyLineEdit
from cutleast_core_lib.ui.widgets.search_bar import SearchBar
from cutleast_core_lib.ui.widgets.url_edit import UrlEdit

from .demo import Demo


class LineEditsDemo(Demo):
    """
    Shows single-line text fields.
    """

    COLORS: list[str] = ["#3c3ce4", "#e51e1e", "#17cd6f"]
    """The suggested colors of the color edit."""

    @override
    @classmethod
    def get_title(cls) -> str:
        return QApplication.translate("LineEditsDemo", "Line Edits")

    @override
    def _init_sections(self) -> None:
        line_edit = QLineEdit()
        line_edit.setPlaceholderText(self.tr("Enter some text..."))
        read_only_edit = QLineEdit(self.tr("Read-only"))
        read_only_edit.setReadOnly(True)
        disabled_edit = QLineEdit(self.tr("Disabled"))
        disabled_edit.setEnabled(False)
        self._add_section("QLineEdit", line_edit, read_only_edit, disabled_edit)

        self._add_section("SearchBar", SearchBar())
        self._add_section("BrowseLineEdit", BrowseLineEdit(Path.cwd()))

        color_edit = ColorLineEdit(LineEditsDemo.COLORS)
        color_edit.setText(LineEditsDemo.COLORS[0])
        self._add_section("ColorLineEdit", color_edit)

        key_edit = KeyLineEdit()
        key_edit.setText("not-a-real-key")
        self._add_section("KeyLineEdit", key_edit)

        url_edit = UrlEdit()
        url_edit.setText("https://github.com/Cutleast")
        self._add_section("UrlEdit", url_edit)
