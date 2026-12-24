"""
Copyright (c) Cutleast
"""

from typing import Annotated, override

from pydantic import BaseModel, Field
from PySide6.QtWidgets import QApplication, QTreeWidget, QTreeWidgetItem

from cutleast_core_lib.core.utilities.formatter import Formatter
from cutleast_core_lib.ui.widgets.tree_widget_editor import TreeWidgetEditor

from .demo import Demo


class TreeViewsDemo(Demo):
    """
    Shows tree views.
    """

    class Item(BaseModel):
        """
        Represents an item of the tree widget editor.
        """

        name: Annotated[str, Field(title="Name")]
        """The displayed name."""

        @override
        def __hash__(self) -> int:
            return id(self)

        @override
        def __str__(self) -> str:
            return self.name

    @override
    @classmethod
    def get_title(cls) -> str:
        return QApplication.translate("TreeViewsDemo", "Tree Views")

    @override
    def _init_sections(self) -> None:
        tree_widget = QTreeWidget()
        tree_widget.setHeaderLabels([self.tr("Name"), self.tr("Size")])
        tree_widget.setAlternatingRowColors(True)
        tree_widget.setFixedHeight(220)
        for folder in (self.tr("Textures"), self.tr("Meshes")):
            item = QTreeWidgetItem([folder])
            for number in range(1, 4):
                name: str = self.tr("File {0}").format(number)
                item.addChild(
                    QTreeWidgetItem([name, Formatter.scale_value(number * 1_500_000)])
                )
            tree_widget.addTopLevelItem(item)
        tree_widget.expandAll()
        tree_widget.resizeColumnToContents(0)
        self._add_section("QTreeWidget", tree_widget)

        editor = TreeWidgetEditor(
            TreeViewsDemo.Item,
            [
                TreeViewsDemo.Item(name=self.tr("Item {0}").format(number))
                for number in range(1, 6)
            ],
        )
        editor.setFixedHeight(260)
        self._add_section("TreeWidgetEditor", editor)
