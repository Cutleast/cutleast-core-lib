"""
Copyright (c) Cutleast
"""

from typing import override

from PySide6.QtWidgets import QApplication

from cutleast_core_lib.ui.utilities.position import Position
from cutleast_core_lib.ui.widgets.dropdown import Dropdown
from cutleast_core_lib.ui.widgets.enum_dropdown import EnumDropdown
from cutleast_core_lib.ui.widgets.enum_placeholder_dropdown import (
    EnumPlaceholderDropdown,
)
from cutleast_core_lib.ui.widgets.placeholder_dropdown import PlaceholderDropdown

from .demo import Demo


class DropdownsDemo(Demo):
    """
    Shows dropdowns.
    """

    @override
    @classmethod
    def get_title(cls) -> str:
        return QApplication.translate("DropdownsDemo", "Dropdowns")

    @override
    def _init_sections(self) -> None:
        items: list[str] = [self.tr("First"), self.tr("Second"), self.tr("Third")]
        placeholder_text: str = self.tr("Please select...")

        dropdown = Dropdown()
        dropdown.addItems(items)
        editable_dropdown = Dropdown()
        editable_dropdown.setEditable(True)
        editable_dropdown.addItems(items)
        disabled_dropdown = Dropdown()
        disabled_dropdown.addItem(self.tr("Disabled"))
        disabled_dropdown.setEnabled(False)
        self._add_section("Dropdown", dropdown, editable_dropdown, disabled_dropdown)

        self._add_section("EnumDropdown", EnumDropdown(Position, Position.Bottom))

        placeholder_dropdown = PlaceholderDropdown(placeholder_text)
        placeholder_dropdown.addItems(items)
        self._add_section("PlaceholderDropdown", placeholder_dropdown)

        self._add_section(
            "EnumPlaceholderDropdown",
            EnumPlaceholderDropdown(Position, placeholder_text=placeholder_text),
        )
