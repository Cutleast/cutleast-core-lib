"""
Copyright (c) Cutleast
"""

import pytest
from PySide6.QtCore import Qt
from pytestqt.qtbot import QtBot

from cutleast_core_lib.test.base_test import BaseTest
from cutleast_core_lib.ui.theme.manager import ThemeManager
from cutleast_core_lib.ui.widgets.suggestion_line_edit import SuggestionLineEdit


class TestSuggestionLineEdit(BaseTest):
    """
    Tests `ui.widgets.suggestion_line_edit.SuggestionLineEdit`.
    """

    chosen: list[str]

    @pytest.fixture
    def widget(self, qtbot: QtBot, _theme_manager: ThemeManager) -> SuggestionLineEdit:
        """
        Fixture to create and provide a SuggestionLineEdit instance for tests.
        """

        self.chosen = []
        line_edit = SuggestionLineEdit()
        line_edit.setEntries(
            [
                (text, lambda text=text: self.chosen.append(text))
                for text in ("General", "Log Level", "UI Mode")
            ]
        )
        qtbot.addWidget(line_edit)
        line_edit.show()
        return line_edit

    def test_return_chooses_first_match(
        self, widget: SuggestionLineEdit, qtbot: QtBot
    ) -> None:
        """
        Test that Enter runs the action of the first match once and clears the field.
        """

        # when
        qtbot.keyClicks(widget, "level")
        qtbot.keyClick(widget, Qt.Key.Key_Return)
        qtbot.wait(10)

        # then
        assert self.chosen == ["Log Level"]
        assert widget.text() == ""

    def test_return_without_match(
        self, widget: SuggestionLineEdit, qtbot: QtBot
    ) -> None:
        """
        Test that Enter does nothing and keeps the text if nothing matches.
        """

        # when
        qtbot.keyClicks(widget, "nothing")
        qtbot.keyClick(widget, Qt.Key.Key_Return)

        # then
        assert self.chosen == []
        assert widget.text() == "nothing"
