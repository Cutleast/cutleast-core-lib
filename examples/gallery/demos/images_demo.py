"""
Copyright (c) Cutleast
"""

from typing import override

from PySide6.QtGui import QColor, QLinearGradient, QPainter, QPixmap
from PySide6.QtWidgets import QApplication, QPushButton

from cutleast_core_lib.ui.widgets.image_label import ImageLabel
from cutleast_core_lib.ui.widgets.image_viewer import ImageViewer
from cutleast_core_lib.ui.widgets.url_image_label import UrlImageLabel

from .demo import Demo


class ImagesDemo(Demo):
    """
    Shows images.
    """

    __image_viewer: ImageViewer

    @override
    @classmethod
    def get_title(cls) -> str:
        return QApplication.translate("ImagesDemo", "Images")

    @override
    def _init_sections(self) -> None:
        pixmap: QPixmap = ImagesDemo.__create_pixmap()

        self._add_row(
            self.tr("ImageLabel (Double-Click to Enlarge)"),
            ImageLabel(pixmap),
            ImageLabel(pixmap, round_pixmap=True),
        )

        url_image_labels: list[UrlImageLabel] = [
            UrlImageLabel(rounded=True, double_clickable=True) for _ in range(3)
        ]
        for label in url_image_labels:
            label.setFixedSize(pixmap.size())
        url_image_labels[1].setPixmap(pixmap)
        url_image_labels[2].setText(self.tr("No image available"))
        self._add_row(self.tr("UrlImageLabel (Loading, Image, Text)"), *url_image_labels)

        self.__image_viewer = ImageViewer(pixmap)
        button = QPushButton(self.tr("Open..."))
        button.clicked.connect(self.__image_viewer.show)
        self._add_row("ImageViewer", button)

    @staticmethod
    def __create_pixmap() -> QPixmap:
        """
        Creates an image with a gradient.

        Returns:
            QPixmap: The image.
        """

        pixmap = QPixmap(320, 180)
        gradient = QLinearGradient(0, 0, pixmap.width(), pixmap.height())
        gradient.setColorAt(0, QColor("#3c3ce4"))
        gradient.setColorAt(1, QColor("#17cd6f"))
        painter = QPainter(pixmap)
        painter.fillRect(pixmap.rect(), gradient)
        painter.end()

        return pixmap
