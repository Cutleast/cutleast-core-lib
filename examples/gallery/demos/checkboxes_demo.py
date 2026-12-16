"""
Copyright (c) Cutleast
"""

from typing import override

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QAbstractButton, QApplication, QCheckBox, QRadioButton

from cutleast_core_lib.ui.utilities.position import Position
from cutleast_core_lib.ui.widgets.enum_radiobutton_widget import EnumRadiobuttonsWidget

from .demo import Demo


class CheckboxesDemo(Demo):
    """
    Shows checkboxes and radio buttons.
    """

    @override
    @classmethod
    def get_title(cls) -> str:
        return QApplication.translate("CheckboxesDemo", "Checkboxes & Radio Buttons")

    @override
    def _init_sections(self) -> None:
        self._add_section("QCheckBox", *self.__create_variants(QCheckBox))
        self._add_section("QRadioButton", *self.__create_variants(QRadioButton))
        self._add_section(
            "EnumRadiobuttonsWidget",
            EnumRadiobuttonsWidget(Position, Position.Bottom, Qt.Orientation.Horizontal),
        )

    def __create_variants(
        self, button_type: type[QCheckBox | QRadioButton]
    ) -> list[QAbstractButton]:
        """
        Creates a button for each combination of states.

        Args:
            button_type (type[QCheckBox] | type[QRadioButton]): The type of the buttons.

        Returns:
            list[QAbstractButton]: The buttons.
        """

        result: list[QAbstractButton] = []
        for text, checked, enabled in (
            (self.tr("Unchecked"), False, True),
            (self.tr("Checked"), True, True),
            (self.tr("Disabled"), False, False),
            (self.tr("Checked and disabled"), True, False),
        ):
            button: QAbstractButton = button_type(text)
            # Otherwise, only one radio button could be checked.
            button.setAutoExclusive(enabled and button_type is QRadioButton)
            button.setChecked(checked)
            button.setEnabled(enabled)
            result.append(button)

        return result
