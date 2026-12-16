"""
Copyright (c) Cutleast
"""

from typing import override

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QLabel, QPushButton, QWidget

from cutleast_core_lib.ui.widgets.divider import Divider
from cutleast_core_lib.ui.widgets.flow_layout import FlowLayout
from cutleast_core_lib.ui.widgets.section_area_widget import SectionAreaWidget
from cutleast_core_lib.ui.widgets.smooth_scroll_area import SmoothScrollArea

from .demo import Demo


class ContainersDemo(Demo):
    """
    Shows containers and layouts.
    """

    @override
    @classmethod
    def get_title(cls) -> str:
        return QApplication.translate("ContainersDemo", "Containers & Layouts")

    @override
    def _init_sections(self) -> None:
        self._add_section(
            "QGroupBox", QLabel(self.tr("All sections here are group boxes."))
        )
        self.__init_dividers()
        self.__init_section_areas()

        flow_widget = QWidget()
        flow_layout = FlowLayout(flow_widget)
        for number in range(1, 21):
            flow_layout.addWidget(QPushButton(self.tr("Button {0}").format(number)))
        self._add_section("FlowLayout", flow_widget)

        lines: list[str] = [
            self.tr("This is line {0}.").format(number) for number in range(1, 51)
        ]
        scroll_area = SmoothScrollArea()
        scroll_area.setFixedHeight(130)
        scroll_area.setWidget(QLabel("\n".join(lines)))
        self._add_section("SmoothScrollArea & SmoothScrollBar", scroll_area)

    def __init_dividers(self) -> None:
        """
        Initializes the sections with the dividers.
        """

        self._add_section(
            self.tr("Divider (Horizontal)"),
            QLabel(self.tr("Above")),
            Divider(),
            QLabel(self.tr("Below")),
        )
        self._add_row(
            self.tr("Divider (Vertical)"),
            QLabel(self.tr("Left")),
            Divider(Qt.Orientation.Vertical),
            QLabel(self.tr("Right")),
        )

    def __init_section_areas(self) -> None:
        """
        Initializes the sections with the collapsible areas.
        """

        self._add_section(
            self.tr("SectionAreaWidget (Downwards)"),
            SectionAreaWidget(
                QLabel(self.tr("Header")),
                QLabel(self.tr("Content")),
                SectionAreaWidget.TogglePosition.Left,
                SectionAreaWidget.Direction.Down,
            ),
        )
        self._add_section(
            self.tr("SectionAreaWidget (Upwards)"),
            SectionAreaWidget(
                QLabel(self.tr("Header")),
                QLabel(self.tr("Content")),
                SectionAreaWidget.TogglePosition.Right,
                SectionAreaWidget.Direction.Up,
            ),
        )
