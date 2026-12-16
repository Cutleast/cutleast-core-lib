"""
Copyright (c) Cutleast
"""

from typing import Optional, override

from PySide6.QtWidgets import QApplication, QLabel, QPushButton

from cutleast_core_lib.ui.utilities.position import Position
from cutleast_core_lib.ui.widgets.enum_dropdown import EnumDropdown
from cutleast_core_lib.ui.widgets.popup import Popup
from cutleast_core_lib.ui.widgets.toast import Toast

from .demo import Demo


class PopupsDemo(Demo):
    """
    Shows popups, toasts and tooltips.
    """

    __position_dropdown: EnumDropdown[Position]
    __popup: Optional[Popup]
    __toast: Optional[Toast]

    @override
    @classmethod
    def get_title(cls) -> str:
        return QApplication.translate("PopupsDemo", "Popups & Tooltips")

    @override
    def _init_sections(self) -> None:
        self.__popup = None
        self.__toast = None

        self.__position_dropdown = EnumDropdown(Position, Position.Bottom)
        self._add_section(self.tr("Position"), self.__position_dropdown)

        popup_button = QPushButton(self.tr("Show Popup"))
        popup_button.clicked.connect(self.__show_popup)
        self._add_row("Popup", popup_button)

        toast_button = QPushButton(self.tr("Show Toast"))
        toast_button.clicked.connect(self.__show_toast)
        self._add_row("Toast", toast_button)

        tooltip_label = QLabel(self.tr("Hover over this text."))
        tooltip_label.setToolTip(self.tr("This is a <b>tooltip</b>."))
        self._add_section("TooltipPopup", tooltip_label)

    def __show_popup(self) -> None:
        """
        Shows a popup at the selected position.
        """

        if self.__popup is None:
            self.__popup = Popup(timeout=5, parent=self.window())
            self.__popup.setWidget(QLabel(self.tr("An update is available!")))

        self.__popup.setPosition(self.__position_dropdown.getCurrentValue())
        self.__popup.show()

    def __show_toast(self) -> None:
        """
        Shows a toast at the selected position.
        """

        if self.__toast is None:
            self.__toast = Toast(self.tr("Copied to clipboard!"), parent=self.window())

        self.__toast.setPosition(self.__position_dropdown.getCurrentValue())
        self.__toast.show()
