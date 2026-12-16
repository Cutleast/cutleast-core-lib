"""
Copyright (c) Cutleast
"""

from typing import override

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QSlider

from cutleast_core_lib.ui.widgets.double_spin_box import DoubleSpinBox
from cutleast_core_lib.ui.widgets.spin_box import SpinBox

from .demo import Demo


class NumbersDemo(Demo):
    """
    Shows fields for numbers.
    """

    @override
    @classmethod
    def get_title(cls) -> str:
        return QApplication.translate("NumbersDemo", "Numbers")

    @override
    def _init_sections(self) -> None:
        spin_box = SpinBox()
        spin_box.setRange(0, 100)
        slider = QSlider(Qt.Orientation.Horizontal)
        slider.setRange(0, 100)
        spin_box.valueChanged.connect(slider.setValue)
        slider.valueChanged.connect(spin_box.setValue)
        slider.setValue(40)

        self._add_section("SpinBox", spin_box)
        self._add_section("DoubleSpinBox", DoubleSpinBox())
        self._add_section("QSlider", slider)
