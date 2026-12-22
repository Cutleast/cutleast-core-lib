"""
Copyright (c) Cutleast
"""

from typing import override

from PySide6.QtWidgets import QApplication, QPlainTextEdit

from cutleast_core_lib.ui.utilities.text_edit_history import TextEditHistory
from cutleast_core_lib.ui.widgets.collapsible_text_edit import CollapsibleTextEdit
from cutleast_core_lib.ui.widgets.line_number_text_edit import LineNumberTextEdit
from cutleast_core_lib.ui.widgets.action_script_highlighter import (
    ActionScriptHighlighter,
)
from cutleast_core_lib.ui.widgets.log_widget import LogWidget
from cutleast_core_lib.ui.widgets.stylesheet_text_edit import StylesheetTextEdit
from cutleast_core_lib.ui.widgets.text_diff_view import TextDiffView

from .demo import Demo


class TextEditsDemo(Demo):
    """
    Shows multi-line text fields.
    """

    STYLESHEET: str = """/* Comment */
QPushButton[primary=true]:hover {
    background-color: ${colors.primary_bg_hover};
    padding: 6px;
}"""
    """The text of the stylesheet edit."""

    CODE: str = """function getWidth()
{
    // Comment
    return Math.min(this.width, 100);
}"""
    """The code of the diff view with syntax highlighting."""

    @override
    @classmethod
    def get_title(cls) -> str:
        return QApplication.translate("TextEditsDemo", "Text Edits")

    @override
    def _init_sections(self) -> None:
        lines: list[str] = [
            self.tr("This is line {0}.").format(number) for number in range(1, 9)
        ]
        text: str = "\n".join(lines)

        collapsible_edit = CollapsibleTextEdit()
        collapsible_edit.setPlainText(text)
        self._add_section("CollapsibleTextEdit", collapsible_edit)

        line_number_edit = LineNumberTextEdit()
        line_number_edit.setPlainText(text)
        self.__add_text_edit("LineNumberTextEdit", line_number_edit)

        stylesheet_edit = StylesheetTextEdit()
        stylesheet_edit.setPlainText(TextEditsDemo.STYLESHEET)
        self.__add_text_edit("StylesheetTextEdit", stylesheet_edit)

        self.__add_text_edit("LogWidget", LogWidget("[INFO] The app was started."))

        self.__init_history()
        self.__init_diff_view(lines)

    def __init_history(self) -> None:
        """
        Initializes the section with the history. The button of the text edit opens the
        `TextHistoryDialog`.
        """

        text_edit = QPlainTextEdit(self.tr("This is the first revision."))
        history = TextEditHistory(text_edit)
        text_edit.setPlainText(self.tr("Edit this text and open its history."))
        history.commit()
        self.__add_text_edit("TextEditHistory & TextHistoryDialog", text_edit)

    def __init_diff_view(self, lines: list[str]) -> None:
        """
        Initializes the section with the diff view.

        Args:
            lines (list[str]): The lines of the original text.
        """

        changed_lines: list[str] = [*lines[:2], self.tr("This is new."), *lines[3:]]
        diff_view = TextDiffView()
        diff_view.setFixedHeight(220)
        diff_view.set_titles(self.tr("Before"), self.tr("After"))
        diff_view.set_texts("\n".join(lines), "\n".join(changed_lines))
        self._add_section("TextDiffView", diff_view)

        code_diff_view = TextDiffView()
        code_diff_view.setFixedHeight(130)
        code_diff_view.set_syntax_highlighter(ActionScriptHighlighter)
        code_diff_view.set_texts(
            TextEditsDemo.CODE, TextEditsDemo.CODE.replace("100", "this.maxWidth")
        )
        self._add_section(
            self.tr("TextDiffView with ActionScriptHighlighter"), code_diff_view
        )

    def __add_text_edit(self, title: str, text_edit: QPlainTextEdit) -> None:
        """
        Adds a section with a text edit of a fixed height.

        Args:
            title (str): Title of the section.
            text_edit (QPlainTextEdit): The text edit.
        """

        text_edit.setFixedHeight(130)
        self._add_section(title, text_edit)
