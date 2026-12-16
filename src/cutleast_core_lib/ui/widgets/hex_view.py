"""
Copyright (c) Cutleast
"""

from typing import Optional

from PySide6.QtGui import QColor, QFontDatabase, QTextCharFormat, QTextCursor
from PySide6.QtWidgets import QPlainTextEdit, QTextEdit, QWidget

from ..theme.manager import ThemeManager
from ..theme.models.theme import Theme


class HexView(QPlainTextEdit):
    """
    Read-only hex dump with offsets, bytes and printable characters; a byte range
    can be highlighted in the accent color, e.g. the selected field.

    Styled through the `hex_view` object name.
    """

    __data: bytes
    __base_offset: int
    __bytes_per_line: int
    __highlight: Optional[tuple[int, int]]

    def __init__(
        self, bytes_per_line: int = 8, parent: Optional[QWidget] = None
    ) -> None:
        """
        Args:
            bytes_per_line (int, optional): Bytes shown per line. Defaults to 8.
            parent (Optional[QWidget], optional): Parent widget. Defaults to None.
        """

        super().__init__(parent)

        self.__data = b""
        self.__base_offset = 0
        self.__bytes_per_line = bytes_per_line
        self.__highlight = None
        self.setObjectName("hex_view")
        self.setReadOnly(True)
        self.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        self.setFont(QFontDatabase.systemFont(QFontDatabase.SystemFont.FixedFont))
        ThemeManager.get().theme_changed.connect(self.__on_theme_changed)

    def __on_theme_changed(self, _: Theme) -> None:
        """
        Updates the colors after the application theme changed.

        Args:
            _ (Theme): The new theme.
        """

        self.__apply_highlight()

    def setData(self, data: bytes, base_offset: int = 0) -> None:
        """
        Shows bytes.

        Args:
            data (bytes): The bytes.
            base_offset (int, optional): Offset shown for the first byte. Defaults
                to 0.
        """

        self.__data = data
        self.__base_offset = base_offset
        width: int = self.__bytes_per_line
        lines: list[str] = []
        for offset in range(0, len(data), width):
            chunk: bytes = data[offset : offset + width]
            hex_part: str = " ".join(f"{byte:02x}" for byte in chunk)
            text_part: str = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
            lines.append(
                f"{base_offset + offset:08X}  {hex_part:<{width * 3}} {text_part}"
            )
        self.setPlainText("\n".join(lines))
        self.__apply_highlight()

    def setHighlight(self, start: Optional[int], length: int = 0) -> None:
        """
        Highlights the lines of a byte range.

        Args:
            start (Optional[int]): Index of the first byte in the shown data, or None
                to remove the highlight.
            length (int, optional): Number of bytes. Defaults to 0.
        """

        self.__highlight = (start, max(length, 1)) if start is not None else None
        self.__apply_highlight()

    def __apply_highlight(self) -> None:
        """
        Colors the highlighted lines in the accent color.
        """

        if self.__highlight is None or not self.__data:
            self.setExtraSelections([])
            return

        theme = ThemeManager.get().theme
        text_format = QTextCharFormat()
        text_format.setForeground(QColor(theme.resolve(theme.colors.primary_fg)))
        start, length = self.__highlight
        first_line: int = start // self.__bytes_per_line
        last_line: int = (start + length - 1) // self.__bytes_per_line
        selections: list[QTextEdit.ExtraSelection] = []
        for line in range(first_line, last_line + 1):
            block = self.document().findBlockByLineNumber(line)
            if not block.isValid():
                break
            cursor = QTextCursor(block)
            cursor.movePosition(
                QTextCursor.MoveOperation.EndOfBlock, QTextCursor.MoveMode.KeepAnchor
            )
            selection = QTextEdit.ExtraSelection()
            selection.cursor = cursor  # type: ignore[attr-defined]
            selection.format = text_format  # type: ignore[attr-defined]
            selections.append(selection)
        self.setExtraSelections(selections)
        if selections:
            self.setTextCursor(
                QTextCursor(self.document().findBlockByLineNumber(first_line))
            )
