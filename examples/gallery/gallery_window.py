"""
Copyright (c) Cutleast
"""

from typing import override

from demo_loader import load_demos
from demos.demo import Demo
from PySide6.QtCore import Qt
from PySide6.QtGui import QCloseEvent, QColor
from PySide6.QtOpenGLWidgets import QOpenGLWidget
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QListWidget,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from cutleast_core_lib.ui.alerts.button import AlertButton
from cutleast_core_lib.ui.theme.manager import ThemeManager
from cutleast_core_lib.ui.theme.ui_mode import UiMode
from cutleast_core_lib.ui.utilities.window_manager import WindowManager
from cutleast_core_lib.ui.widgets.color_edit import ColorLineEdit
from cutleast_core_lib.ui.widgets.enum_dropdown import EnumDropdown
from cutleast_core_lib.ui.widgets.extended_main_window import ExtendedMainWindow
from cutleast_core_lib.ui.widgets.search_bar import SearchBar
from cutleast_core_lib.ui.widgets.smooth_scroll_area import SmoothScrollArea


class GalleryWindow(ExtendedMainWindow):
    """
    Main window of the gallery with a list of the demos, the theme settings and the
    current demo.
    """

    ACCENT_COLORS: list[str] = ["#3c3ce4", "#e51e1e", "#a733ff", "#17cd6f", "#1fa3fc"]
    """Suggested accent colors. The first one is the default."""

    SIDEBAR_WIDTH: int = 220
    """Width of the list and the theme settings in pixels."""

    __demos: list[type[Demo]]
    __page_indices: dict[type[Demo], int]

    __search_bar: SearchBar
    __list_widget: QListWidget
    __ui_mode_dropdown: EnumDropdown[UiMode]
    __accent_color_edit: ColorLineEdit
    __pages: QStackedWidget
    __composition_widget: QOpenGLWidget

    @override
    def __init__(self) -> None:
        super().__init__()

        self.__demos = load_demos()
        self.__page_indices = {}

        self.__init_ui()

        self.__search_bar.searchChanged.connect(self.__on_search_changed)
        self.__list_widget.currentRowChanged.connect(self.__show_demo)
        self.__ui_mode_dropdown.currentValueChanged.connect(
            ThemeManager.get().set_ui_mode
        )
        self.__accent_color_edit.textChanged.connect(self.__on_accent_color_changed)

        self.__list_widget.setCurrentRow(0)

    def __init_ui(self) -> None:
        """
        Initializes the user interface.
        """

        self.titleBar().addWidget(
            AlertButton(), stretch=1, alignment=Qt.AlignmentFlag.AlignRight
        )

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        hlayout = QHBoxLayout(central_widget)

        sidebar = QWidget()
        sidebar.setFixedWidth(GalleryWindow.SIDEBAR_WIDTH)
        hlayout.addWidget(sidebar)
        self.__init_sidebar(sidebar)

        self.__pages = QStackedWidget()
        hlayout.addWidget(self.__pages, stretch=1)

        self.__init_composition_widget()

    def __init_sidebar(self, sidebar: QWidget) -> None:
        """
        Initializes the list of the demos and the theme settings.

        Args:
            sidebar (QWidget): The widget that contains them.
        """

        vlayout = QVBoxLayout(sidebar)
        vlayout.setContentsMargins(0, 0, 0, 0)

        self.__search_bar = SearchBar()
        vlayout.addWidget(self.__search_bar)

        self.__list_widget = QListWidget()
        self.__list_widget.addItems([demo.get_title() for demo in self.__demos])
        vlayout.addWidget(self.__list_widget, stretch=1)

        vlayout.addWidget(QLabel(self.tr("UI mode:")))
        self.__ui_mode_dropdown = EnumDropdown(UiMode, UiMode.System)
        vlayout.addWidget(self.__ui_mode_dropdown)

        vlayout.addWidget(QLabel(self.tr("Accent color:")))
        self.__accent_color_edit = ColorLineEdit(GalleryWindow.ACCENT_COLORS)
        self.__accent_color_edit.setText(GalleryWindow.ACCENT_COLORS[0])
        vlayout.addWidget(self.__accent_color_edit)

    def __init_composition_widget(self) -> None:
        """
        Adds a hidden OpenGL widget, so the window uses OpenGL from the start. Otherwise,
        Qt recreates the native window as soon as a demo with an OpenGL widget is shown,
        e.g. the transition overlay of the `StackedWidget`.
        """

        self.__composition_widget = QOpenGLWidget(self)
        self.__composition_widget.setGeometry(0, 0, 1, 1)
        self.__composition_widget.hide()

    def __on_search_changed(self, text: str, case_sensitive: bool) -> None:
        """
        Hides the demos that do not match the search.

        Args:
            text (str): The text to search for.
            case_sensitive (bool): Whether the search is case-sensitive.
        """

        for row, demo in enumerate(self.__demos):
            title: str = demo.get_title()
            matches: bool = (
                text in title if case_sensitive else text.lower() in title.lower()
            )
            self.__list_widget.setRowHidden(row, not matches)

    def __on_accent_color_changed(self, text: str) -> None:
        """
        Applies the accent color as soon as it is valid.

        Args:
            text (str): The entered color.
        """

        if len(text) == len("#rrggbb") and QColor.isValidColorName(text):
            ThemeManager.get().set_primary_color(text)

    def __show_demo(self, index: int) -> None:
        """
        Shows a demo. It is created when it is shown for the first time.

        Args:
            index (int): Index of the demo.
        """

        demo: type[Demo] = self.__demos[index]
        if demo not in self.__page_indices:
            scroll_area = SmoothScrollArea()
            scroll_area.setWidgetResizable(True)
            scroll_area.setWidget(demo())
            self.__page_indices[demo] = self.__pages.addWidget(scroll_area)

        self.__pages.setCurrentIndex(self.__page_indices[demo])

    @override
    def closeEvent(self, event: QCloseEvent) -> None:
        WindowManager.get().close_all()

        super().closeEvent(event)
