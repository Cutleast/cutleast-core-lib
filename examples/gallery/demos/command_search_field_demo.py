"""
Copyright (c) Cutleast
"""

from typing import override

from PySide6.QtWidgets import QLabel

from cutleast_core_lib.ui.widgets.command_search_field import CommandSearchField

from .demo import Demo


class CommandSearchFieldDemo(Demo):
    """
    Shows the search field look-alike for title bars.
    """

    @override
    @classmethod
    def get_title(cls) -> str:
        return "CommandSearchField"

    @override
    def _init_sections(self) -> None:
        field = CommandSearchField(self.tr("Core Lib Gallery"), "Ctrl+K")
        label = QLabel(self.tr("Click the field to open a command palette."))
        field.clicked.connect(lambda: label.setText(self.tr("The field was clicked.")))
        self._add_section("CommandSearchField", field, label)
