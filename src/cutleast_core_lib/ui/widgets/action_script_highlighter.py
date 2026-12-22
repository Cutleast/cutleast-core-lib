"""
Copyright (c) Cutleast
"""

import re
from typing import Optional, override

from PySide6.QtGui import (
    QColor,
    QFont,
    QSyntaxHighlighter,
    QTextCharFormat,
    QTextDocument,
)

from ..theme.manager import ThemeManager
from ..theme.models.theme import Theme


class ActionScriptHighlighter(QSyntaxHighlighter):
    """
    Syntax highlighter for ActionScript 2 that follows the theme.
    """

    KEYWORDS: list[str] = [
        "break", "case", "catch", "class", "continue", "default", "delete", "do",
        "dynamic", "else", "extends", "false", "finally", "for", "function", "get",
        "if", "implements", "import", "in", "instanceof", "interface", "intrinsic",
        "new", "null", "private", "public", "return", "set", "static", "super",
        "switch", "this", "throw", "true", "try", "typeof", "undefined", "var",
        "void", "while", "with",
    ]  # fmt: skip
    """Keywords of ActionScript 2."""

    __COMMENT_STATE: int = 1
    __COMMENT_END: str = "*/"
    # A single pattern, so that comments in strings and strings in comments are right.
    __TOKEN_PATTERN: re.Pattern[str] = re.compile(
        r"(?P<comment>//.*|/\*.*?(?:\*/|$))"
        r"|(?P<string>\"(?:[^\"\\]|\\.)*\"|'(?:[^'\\]|\\.)*')"
        r"|(?P<number>\b(?:0[xX][0-9A-Fa-f]+|\d+(?:\.\d+)?)\b)"
        rf"|(?P<keyword>(?<![\w$])(?:{'|'.join(KEYWORDS)})(?![\w$]))"
        r"|(?P<function>(?<![\w$])[A-Za-z_$][\w$]*(?=\())"
    )

    __formats: dict[str, QTextCharFormat]

    @override
    def __init__(self, document: QTextDocument) -> None:
        """
        Args:
            document (QTextDocument): Document whose code is highlighted.
        """

        super().__init__(document)

        theme_manager: ThemeManager = ThemeManager.get()
        self.__update_theme(theme_manager.theme)
        theme_manager.theme_changed.connect(self.__update_theme)

    def __update_theme(self, theme: Theme) -> None:
        self.__formats = {
            "comment": ActionScriptHighlighter.__format(
                theme.resolve(theme.texts.secondary.color), italic=True
            ),
            "string": ActionScriptHighlighter.__format(
                theme.resolve(theme.colors.warning_fg)
            ),
            "number": ActionScriptHighlighter.__format(
                theme.resolve(theme.colors.caution_fg)
            ),
            "keyword": ActionScriptHighlighter.__format(
                theme.resolve(theme.colors.primary_fg), bold=True
            ),
            "function": ActionScriptHighlighter.__format(
                theme.resolve(theme.colors.information_fg)
            ),
        }
        self.rehighlight()

    @staticmethod
    def __format(
        color: str, *, bold: bool = False, italic: bool = False
    ) -> QTextCharFormat:
        text_format = QTextCharFormat()
        text_format.setForeground(QColor(color))
        text_format.setFontItalic(italic)
        if bold:
            text_format.setFontWeight(QFont.Weight.Bold)

        return text_format

    @override
    def highlightBlock(self, text: str) -> None:
        """
        Highlights a line.

        Args:
            text (str): The line.
        """

        self.setCurrentBlockState(0)
        position: int = 0
        if self.previousBlockState() == ActionScriptHighlighter.__COMMENT_STATE:
            end: int = text.find(ActionScriptHighlighter.__COMMENT_END)
            if end < 0:
                self.setCurrentBlockState(ActionScriptHighlighter.__COMMENT_STATE)
                self.setFormat(0, len(text), self.__formats["comment"])
                return

            position = end + len(ActionScriptHighlighter.__COMMENT_END)
            self.setFormat(0, position, self.__formats["comment"])

        for match in ActionScriptHighlighter.__TOKEN_PATTERN.finditer(text, position):
            kind: Optional[str] = match.lastgroup
            if kind is None:
                continue

            self.setFormat(
                match.start(), match.end() - match.start(), self.__formats[kind]
            )
            token: str = match[0]
            if token.startswith("/*") and (
                len(token) < 4
                or not token.endswith(ActionScriptHighlighter.__COMMENT_END)
            ):
                self.setCurrentBlockState(ActionScriptHighlighter.__COMMENT_STATE)
