"""
Copyright (c) Cutleast
"""

from typing import override

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from cutleast_core_lib.ui.widgets.animated_tab_bar import AnimatedTabBar
from cutleast_core_lib.ui.widgets.stacked_widget import StackedWidget
from cutleast_core_lib.ui.widgets.tab_widget import TabWidget

from .demo import Demo


class TabsDemo(Demo):
    """
    Shows tabs and stacked widgets.
    """

    @override
    @classmethod
    def get_title(cls) -> str:
        return QApplication.translate("TabsDemo", "Tabs & Stacks")

    @override
    def _init_sections(self) -> None:
        titles: list[str] = [
            self.tr("General"),
            self.tr("Appearance"),
            self.tr("Advanced"),
        ]

        tab_widget = TabWidget()
        for title in titles:
            tab_widget.addTab(QLabel(title), title)
        self._add_section("TabWidget", tab_widget)

        tab_bar = AnimatedTabBar()
        tab_bar.setMovable(True)
        tab_bar.setTabsClosable(True)
        tab_bar.tabCloseRequested.connect(tab_bar.removeTab)
        for title in titles:
            tab_bar.addTab(title)
        self._add_row(self.tr("AnimatedTabBar (Movable and Closable)"), tab_bar)

        self.__init_stacked_widget(titles)

    def __init_stacked_widget(self, titles: list[str]) -> None:
        """
        Initializes the section with the stacked widget.

        Args:
            titles (list[str]): The texts of the pages.
        """

        stacked_widget = StackedWidget(orientation=Qt.Orientation.Horizontal)
        stacked_widget.setFixedHeight(80)
        for title in titles:
            # A label is transparent, so the pages would overlap during the transition.
            page = QWidget()
            vlayout = QVBoxLayout(page)
            label = QLabel(title)
            label.setProperty("title", True)
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            vlayout.addWidget(label)
            stacked_widget.addWidget(page)

        previous_button = QPushButton(self.tr("Previous"))
        previous_button.clicked.connect(stacked_widget.slideInPrev)
        next_button = QPushButton(self.tr("Next"))
        next_button.clicked.connect(stacked_widget.slideInNext)
        self._add_section("StackedWidget", stacked_widget, previous_button, next_button)
