"""
Copyright (c) Cutleast
"""

import pytest
from PySide6.QtGui import QTextDocument
from pytestqt.qtbot import QtBot

from cutleast_core_lib.test.base_test import BaseTest
from cutleast_core_lib.ui.widgets.action_script_highlighter import (
    ActionScriptHighlighter,
)


class TestActionScriptHighlighter(BaseTest):
    """
    Tests
    `cutleast_core_lib.ui.widgets.action_script_highlighter.ActionScriptHighlighter`.
    """

    @pytest.mark.parametrize(
        "text, expected",
        [
            ("var width = 0x1F + 1.5;", ["var", "0x1F", "1.5"]),
            ("this.show(returned);", ["this", "show"]),
            ('a = "http://\\"x"; // "b"', ['"http://\\"x"', '// "b"']),
            ("a; /* if\nwhile\n*/ if /**/ b", ["/* if", "while", "*/", "if", "/**/"]),
            ("$this = this$;", []),
        ],
    )
    def test_highlight(self, qtbot: QtBot, text: str, expected: list[str]) -> None:
        """
        Tests that keywords, functions, numbers, strings and comments are highlighted.

        Args:
            qtbot (QtBot): Qt test fixture.
            text (str): Code.
            expected (list[str]): Highlighted parts.
        """

        # given
        document = QTextDocument(text)

        # when
        highlighter = ActionScriptHighlighter(document)
        highlighter.rehighlight()

        # then
        parts: list[str] = []
        for number in range(document.blockCount()):
            block = document.findBlockByNumber(number)
            for span in block.layout().formats():
                start: int = span.start  # pyrefly: ignore [missing-attribute]
                length: int = span.length  # pyrefly: ignore [missing-attribute]
                parts.append(block.text()[start : start + length])
        assert parts == expected
