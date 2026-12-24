"""
Copyright (c) Cutleast
"""

from typing import Optional, override

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QResizeEvent
from PySide6.QtWidgets import (
    QPlainTextEdit,
    QPushButton,
    QSizePolicy,
    QWidget,
)

from ..theme.manager import ThemeManager
from ..utilities.icon_provider import IconProvider
from .icon_button import IconButton


class CollapsibleTextEdit(QPlainTextEdit):
    """
    A text edit widget that can be collapsed and expanded.
    """

    MAX_HEIGHT: int = 16777215
    """The maximum height the text edit can have when expanded."""

    toggled = Signal(bool)
    """
    Signal emitted when the text edit is collapsed or expanded.

    Args:
        bool: `True` if expanded, `False` if collapsed.
    """

    __toggle_button: QPushButton
    __toggle_icon: IconProvider.ThemeIconBinding

    @override
    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)

        self.setProperty("has_button", True)

        self.__init_ui()

        self.__toggle_button.toggled.connect(self.__toggle)

        self.__toggle_icon.refresh()
        self.adjustSize()

    def __init_ui(self) -> None:
        self.__toggle_button = IconButton()
        self.__toggle_button.setParent(self)
        self.__toggle_icon = IconProvider.bind_custom_icon(
            self.__toggle_button,
            self.__toggle_button.setIcon,
            lambda: IconProvider.get_icon(
                "arrow_up" if self.isExpanded() else "arrow_down",
                color_on=IconProvider.Color.Text,
            ),
        )
        self.__toggle_button.setObjectName("toggle_button")
        self.__toggle_button.setProperty("transparent", True)
        self.__toggle_button.setCheckable(True)
        self.__toggle_button.setChecked(True)
        self.__toggle_button.show()

    @override
    def resizeEvent(self, e: QResizeEvent) -> None:
        super().resizeEvent(e)

        self.__update_button_position()

    def __update_button_position(self) -> None:
        self.__toggle_button.move(self.width() - self.__toggle_button.width(), 0)

    def __toggle(self, expanded: bool) -> None:
        if expanded:
            self.__toggle_button.setToolTip(self.tr("Reduce"))
            self.setMinimumHeight(70)
            self.setMaximumHeight(CollapsibleTextEdit.MAX_HEIGHT)
            self.setSizePolicy(
                self.sizePolicy().horizontalPolicy(), QSizePolicy.Policy.Expanding
            )
            self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        else:
            self.__toggle_button.setToolTip(self.tr("Expand"))
            self.setFixedHeight(30)
            self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
            self.verticalScrollBar().setValue(0)

        self.__toggle_icon.refresh()
        self.setProperty("expanded", expanded)
        ThemeManager.update_widget_styles(self)

        self.toggled.emit(expanded)

    def setExpanded(self, expanded: bool) -> None:
        """
        Sets the expanded state of the section.

        Args:
            expanded (bool): Whether the section should be expanded.
        """

        self.__toggle_button.setChecked(expanded)

    def isExpanded(self) -> bool:
        """
        Returns:
            bool: Whether the section is currently expanded.
        """

        return self.__toggle_button.isChecked()

    def toggle(self) -> None:
        """
        Toggles the expanded state of the text edit.
        """

        self.__toggle_button.toggle()


if __name__ == "__main__":
    from PySide6.QtWidgets import QApplication, QVBoxLayout

    app = QApplication()

    window = QWidget()
    layout = QVBoxLayout()
    window.setLayout(layout)

    layout.addWidget(CollapsibleTextEdit())

    layout.addStretch()

    window.show()
    app.exec()
