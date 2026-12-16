"""
Copyright (c) Cutleast
"""

from typing import override

from PySide6.QtWidgets import QLabel

from cutleast_core_lib.ui.widgets.suggestion_line_edit import SuggestionLineEdit

from .demo import Demo


class SuggestionLineEditDemo(Demo):
    """
    Shows the search field with suggestions.
    """

    @override
    @classmethod
    def get_title(cls) -> str:
        return "SuggestionLineEdit"

    @override
    def _init_sections(self) -> None:
        label = QLabel(self.tr("Enter an 'e' and choose an entry."))
        texts: list[str] = [
            self.tr("Accent Color"),
            self.tr("General"),
            self.tr("Log Level"),
            self.tr("UI Mode"),
        ]
        line_edit = SuggestionLineEdit()
        line_edit.setEntries(
            [
                (
                    text,
                    lambda text=text: label.setText(self.tr("Chosen: {0}").format(text)),
                )
                for text in texts
            ]
        )
        self._add_section("SuggestionLineEdit", line_edit, label)
