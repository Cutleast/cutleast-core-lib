"""
Copyright (c) Cutleast
"""

from typing import Optional, override

from PySide6.QtCore import Qt
from PySide6.QtGui import QResizeEvent, QShowEvent
from PySide6.QtWidgets import QSplitter, QWidget


class LayoutSplitter(QSplitter):
    """
    Keeps a binary splitter's intended ratio across resize and hide/show cycles.
    """

    __ratio: float

    @override
    def __init__(
        self, orientation: Qt.Orientation, ratio: float, parent: Optional[QWidget] = None
    ) -> None:
        """
        Args:
            orientation (Qt.Orientation): Splitter direction.
            ratio (float): Validated first-child share between zero and one.
            parent (Optional[QWidget]): Owning workspace.
        """

        super().__init__(orientation, parent)

        self.__ratio = ratio

        self.__init_ui()

        self.splitterMoved.connect(self.__on_splitter_moved)

    def __init_ui(self) -> None:
        self.setChildrenCollapsible(False)
        self.setHandleWidth(6)
        self.setOpaqueResize(True)

    @property
    def ratio(self) -> float:
        """Intended first-child share, updated only by an explicit handle move."""

        return self.__ratio

    def __apply_ratio(self) -> None:
        """
        Applies the saved proportion while respecting the children's minimum sizes.
        """

        extent: int = (
            self.width()
            if self.orientation() == Qt.Orientation.Horizontal
            else self.height()
        )
        available: int = max(2, extent - self.handleWidth())
        first: int = max(1, round(available * self.__ratio))
        self.setSizes([first, max(1, available - first)])

    def __on_splitter_moved(self, position: int, index: int) -> None:
        """
        Records the user-selected ratio after moving a splitter handle.

        Args:
            position (int): Handle position supplied by Qt.
            index (int): Handle index supplied by Qt.
        """

        sizes: list[int] = self.sizes()
        total: int = sum(sizes)
        if len(sizes) == 2 and total > 0:
            self.__ratio = min(0.999999, max(0.000001, sizes[0] / total))

    @override
    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)

        self.__apply_ratio()

    @override
    def showEvent(self, event: QShowEvent) -> None:
        super().showEvent(event)

        self.__apply_ratio()
