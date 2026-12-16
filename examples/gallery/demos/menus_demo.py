"""
Copyright (c) Cutleast
"""

from typing import override

from PySide6.QtCore import Qt
from PySide6.QtGui import QAction
from PySide6.QtWidgets import (
    QApplication,
    QLabel,
    QMenu,
    QPushButton,
    QToolBar,
    QTreeWidget,
    QTreeWidgetItem,
    QWidgetAction,
)

from cutleast_core_lib.ui.utilities.icon_provider import IconProvider
from cutleast_core_lib.ui.widgets.menu import Menu
from cutleast_core_lib.ui.widgets.menu_checkbox import MenuCheckBox
from cutleast_core_lib.ui.widgets.tree_menu import TreeMenu

from .demo import Demo


class MenusDemo(Demo):
    """
    Shows menus and toolbars.
    """

    @override
    @classmethod
    def get_title(cls) -> str:
        return QApplication.translate("MenusDemo", "Menus & Toolbars")

    @override
    def _init_sections(self) -> None:
        self.__init_menu()
        self.__init_checkbox_menu()
        self.__init_tree_menu()

        toolbar = QToolBar()
        self.__add_actions(toolbar)
        toolbar.addSeparator()
        toolbar.addWidget(QLabel(self.tr("Label")))
        self._add_row("QToolBar", toolbar)

    def __init_menu(self) -> None:
        """
        Initializes the section with a menu that has a submenu.
        """

        menu = Menu(parent=self)
        self.__add_actions(menu)
        menu.addSeparator()
        submenu = Menu(title=self.tr("Submenu"), parent=menu)
        self.__add_actions(submenu)
        menu.addMenu(submenu)
        disabled_action: QAction = menu.addAction(self.tr("Disabled"))
        disabled_action.setEnabled(False)
        self._add_row("Menu", self.__create_menu_button(menu))

    def __init_checkbox_menu(self) -> None:
        """
        Initializes the section with a menu that contains checkboxes.
        """

        menu = Menu(parent=self)
        for text in (self.tr("Show errors"), self.tr("Show warnings")):
            action = QWidgetAction(menu)
            action.setDefaultWidget(MenuCheckBox(text))
            menu.addAction(action)
        self._add_row("MenuCheckBox", self.__create_menu_button(menu))

    def __init_tree_menu(self) -> None:
        """
        Initializes the section with the context menu of a tree widget.
        """

        tree_widget = QTreeWidget()
        tree_widget.setHeaderLabels([self.tr("Right-click on an item")])
        tree_widget.setFixedHeight(130)
        for name in (self.tr("First"), self.tr("Second")):
            item = QTreeWidgetItem([name])
            item.addChild(QTreeWidgetItem([self.tr("Child")]))
            tree_widget.addTopLevelItem(item)

        menu = TreeMenu()
        menu.setParent(tree_widget, menu.windowFlags())
        menu.expand_all_clicked.connect(tree_widget.expandAll)
        menu.collapse_all_clicked.connect(tree_widget.collapseAll)
        tree_widget.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        tree_widget.customContextMenuRequested.connect(lambda _: menu.open())
        self._add_section("TreeMenu", tree_widget)

    def __add_actions(self, target: QMenu | QToolBar) -> None:
        """
        Adds example actions to a menu or a toolbar.

        Args:
            target (QMenu | QToolBar): The menu or toolbar.
        """

        for text, icon_name in (
            (self.tr("Copy"), "mdi6.content-copy"),
            (self.tr("Cut"), "mdi6.content-cut"),
            (self.tr("Paste"), "mdi6.content-paste"),
        ):
            action = QAction(text, target)
            IconProvider.bind_qta_icon(action, action.setIcon, icon_name)
            target.addAction(action)

    def __create_menu_button(self, menu: Menu) -> QPushButton:
        """
        Creates a button that opens a menu.

        Args:
            menu (Menu): The menu.

        Returns:
            QPushButton: The button.
        """

        button = QPushButton(self.tr("Open Menu..."))
        button.clicked.connect(
            lambda: menu.exec(button.mapToGlobal(button.rect().bottomLeft()))
        )

        return button
