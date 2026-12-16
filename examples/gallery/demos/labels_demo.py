"""
Copyright (c) Cutleast
"""

from typing import override

from PySide6.QtWidgets import QApplication, QLabel

from cutleast_core_lib.ui.widgets.collapsible_label import CollapsibleLabel
from cutleast_core_lib.ui.widgets.elided_label import ElidedLabel
from cutleast_core_lib.ui.widgets.help_label import HelpLabel
from cutleast_core_lib.ui.widgets.lcd_number import LCDNumber

from .demo import Demo


class LabelsDemo(Demo):
    """
    Shows labels.
    """

    @override
    @classmethod
    def get_title(cls) -> str:
        return QApplication.translate("LabelsDemo", "Labels")

    @override
    def _init_sections(self) -> None:
        self.__init_styles()
        self.__init_states()
        self.__init_widgets()

    def __init_styles(self) -> None:
        """
        Initializes the section with the text styles.
        """

        self._add_section(
            self.tr("Text Styles"),
            QLabel(self.tr("Regular")),
            LabelsDemo.__create_label(self.tr("Title"), "title", True),
            LabelsDemo.__create_label(self.tr("Subtitle"), "subtitle", True),
            LabelsDemo.__create_label(self.tr("Emphasized"), "emphasized", True),
            LabelsDemo.__create_label(self.tr("Secondary"), "secondary", True),
            LabelsDemo.__create_label(self.tr("Monospace"), "monospace", True),
        )

    def __init_states(self) -> None:
        """
        Initializes the section with the states.
        """

        self._add_section(
            self.tr("States"),
            LabelsDemo.__create_label(self.tr("Primary"), "primary", True),
            LabelsDemo.__create_label(self.tr("Error"), "state", "error"),
            LabelsDemo.__create_label(self.tr("Warning"), "state", "warning"),
            LabelsDemo.__create_label(self.tr("Success"), "state", "success"),
            LabelsDemo.__create_label(self.tr("Information"), "state", "information"),
        )

    def __init_widgets(self) -> None:
        """
        Initializes the sections with special labels.
        """

        long_text: str = self.tr("This is a sentence of a very long text.") + " "
        long_text *= 8

        self._add_section("ElidedLabel", ElidedLabel(long_text))

        collapsible_label = CollapsibleLabel(long_text)
        collapsible_label.setWordWrap(True)
        self._add_section("CollapsibleLabel", collapsible_label)

        self._add_section("HelpLabel", HelpLabel(self.tr("This explains a setting.")))

        lcd_number = LCDNumber()
        lcd_number.setFixedHeight(48)
        lcd_number.display(1234)
        self._add_section("LCDNumber", lcd_number)

    @staticmethod
    def __create_label(text: str, property_name: str, value: str | bool) -> QLabel:
        """
        Creates a label with a property that changes its style.

        Args:
            text (str): Text of the label.
            property_name (str): Name of the property.
            value (str | bool): Value of the property.

        Returns:
            QLabel: The label.
        """

        label = QLabel(text)
        label.setProperty(property_name, value)

        return label
