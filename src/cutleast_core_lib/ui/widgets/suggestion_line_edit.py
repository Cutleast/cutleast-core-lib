"""
Copyright (c) Cutleast
"""

from collections.abc import Callable
from typing import Optional, cast

from PySide6.QtCore import QModelIndex, Qt, QTimer
from PySide6.QtGui import QAction, QStandardItem, QStandardItemModel
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCompleter,
    QLineEdit,
    QStyledItemDelegate,
    QWidget,
)

from ..utilities.icon_provider import IconProvider


class SuggestionLineEdit(QLineEdit):
    """
    Search field that suggests entries while typing and runs the action of the chosen
    one, e.g. to find pages and settings of an application. Enter chooses the first
    match. The field is cleared afterwards.

    The popup is styled through the `suggestion_popup` object name.
    """

    ACTION_ROLE: int = Qt.ItemDataRole.UserRole + 1
    """Item role of the actions."""

    MAX_VISIBLE_ENTRIES: int = 12
    """Number of entries the popup shows without scrolling."""

    __model: QStandardItemModel
    __completer: QCompleter
    __popup: QAbstractItemView

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        """
        Args:
            parent (Optional[QWidget], optional): Parent widget. Defaults to None.
        """

        super().__init__(parent)

        self.setPlaceholderText(self.tr("Search..."))

        search_action = QAction(self)
        IconProvider.bind_qta_icon(
            search_action,
            search_action.setIcon,
            "mdi6.magnify",
            color=IconProvider.Color.Secondary,
        )
        self.addAction(search_action, QLineEdit.ActionPosition.LeadingPosition)

        self.__model = QStandardItemModel(self)
        self.__completer = QCompleter(self.__model, self)
        self.__completer.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.__completer.setFilterMode(Qt.MatchFlag.MatchContains)
        self.__completer.setMaxVisibleItems(SuggestionLineEdit.MAX_VISIBLE_ENTRIES)
        self.setCompleter(self.__completer)

        self.__popup = cast(QAbstractItemView, self.__completer.popup())
        self.__popup.setObjectName("suggestion_popup")
        # The default delegate of completers ignores the stylesheet
        self.__popup.setItemDelegate(QStyledItemDelegate(self.__popup))

        # The type stubs do not know the overloads of signals
        activated = self.__completer.activated[QModelIndex]  # type: ignore[index]
        activated.connect(self.__on_activated)
        self.returnPressed.connect(self.__on_return_pressed)

    def setEntries(self, entries: list[tuple[str, Callable[[], None]]]) -> None:
        """
        Sets what can be found.

        Args:
            entries (list[tuple[str, Callable[[], None]]]):
                The text of each entry and the function that is called when the user
                chooses it.
        """

        self.__model.clear()
        for text, action in entries:
            item = QStandardItem(text)
            item.setData(action, SuggestionLineEdit.ACTION_ROLE)
            self.__model.appendRow(item)

    def __on_return_pressed(self) -> None:
        """
        Chooses the first match.
        """

        # The text is empty if an entry was just chosen in the popup
        if self.text() and self.__completer.completionCount() > 0:
            self.__on_activated(self.__completer.completionModel().index(0, 0))

    def __on_activated(self, index: QModelIndex) -> None:
        """
        Clears the field and runs the action of an entry.

        Args:
            index (QModelIndex): Index of the chosen entry.
        """

        action = cast(
            Optional[Callable[[], None]], index.data(SuggestionLineEdit.ACTION_ROLE)
        )
        if action is None:
            return

        # The completer writes the text of the entry into the field after this signal
        QTimer.singleShot(0, self, self.clear)
        self.clear()
        self.clearFocus()
        self.__popup.hide()
        action()
