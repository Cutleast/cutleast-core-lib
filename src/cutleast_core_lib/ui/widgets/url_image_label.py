"""
Copyright (c) Cutleast
"""

import logging
from pathlib import Path
from typing import Any, ClassVar, Optional

from PySide6.QtCore import QCoreApplication, QSize, Qt, QUrl
from PySide6.QtGui import QPixmap
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkReply, QNetworkRequest
from PySide6.QtSvgWidgets import QSvgWidget
from PySide6.QtWidgets import QLabel, QSizePolicy, QStackedWidget, QVBoxLayout, QWidget

from cutleast_core_lib.core.cache.cache import Cache
from cutleast_core_lib.core.utilities.hash import sha256_hash
from cutleast_core_lib.core.utilities.qt_res_provider import read_resource
from cutleast_core_lib.core.utilities.web_utils import (
    WEB_CACHE_FOLDER,
    WEB_CACHE_MAX_AGE,
)

from ..theme.manager import ThemeManager
from ..theme.models.theme import Theme
from .image_label import ImageLabel


class UrlImageLabel(QStackedWidget):
    """
    A widget that asynchronously downloads an image from a URL and displays it scaled to
    the widget size.

    While the download is in progress (or if nothing has been set yet) an animated
    loading spinner is shown instead. When the download fails, the spinner is replaced by
    an error text with the reason as tooltip. Downloaded images are cached together with
    the results of `core.utilities.web_utils.get_raw_web_content()`.
    """

    SPINNER_SIZE: int = 48
    """The width and height of the loading spinner."""

    TIMEOUT: int = 20_000
    """The time in milliseconds after which a stalled download fails."""

    log: logging.Logger = logging.getLogger("UrlImageLabel")

    __network_manager: ClassVar[Optional[QNetworkAccessManager]] = None

    __spinner_widget: QWidget
    __spinner: QSvgWidget
    __image_label: ImageLabel
    __text_label: QLabel
    __reply: Optional[QNetworkReply]

    def __init__(
        self,
        rounded: bool = False,
        double_clickable: bool = False,
        parent: Optional[QWidget] = None,
    ) -> None:
        """
        Args:
            rounded (bool, optional):
                Whether to display the image with rounded corners. Defaults to False.
            double_clickable (bool, optional):
                Whether to open the image in a separate window when double-clicked.
                Defaults to False.
            parent (Optional[QWidget], optional): Parent widget. Defaults to None.
        """

        super().__init__(parent)

        self.__reply = None

        self.__init_ui(rounded, double_clickable)

        ThemeManager.get().theme_changed.connect(self.__on_theme_changed)

    def __init_ui(self, rounded: bool, double_clickable: bool) -> None:
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        self.__init_spinner()

        self.__image_label = ImageLabel(
            QPixmap(), round_pixmap=rounded, enable_viewer=double_clickable
        )
        # The size of the image must not affect the layout.
        self.__image_label.setSizePolicy(
            QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Ignored
        )
        self.addWidget(self.__image_label)

        self.__text_label = QLabel()
        self.__text_label.setProperty("secondary", True)
        self.__text_label.setTextFormat(Qt.TextFormat.PlainText)
        self.__text_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.__text_label.setWordWrap(True)
        self.addWidget(self.__text_label)

    def __init_spinner(self) -> None:
        self.__spinner_widget = QWidget()
        self.__spinner_widget.setProperty("transparent", True)
        self.addWidget(self.__spinner_widget)

        vlayout = QVBoxLayout()
        vlayout.setContentsMargins(0, 0, 0, 0)
        self.__spinner_widget.setLayout(vlayout)

        self.__spinner = QSvgWidget()
        self.__spinner.setProperty("transparent", True)
        self.__spinner.setFixedSize(
            QSize(UrlImageLabel.SPINNER_SIZE, UrlImageLabel.SPINNER_SIZE)
        )
        self.__on_theme_changed(ThemeManager.get().theme)
        vlayout.addWidget(self.__spinner, alignment=Qt.AlignmentFlag.AlignCenter)

    def __on_theme_changed(self, theme: Theme) -> None:
        svg: str = read_resource(":/core-lib/icons/spinner.svg").replace(
            ' stroke="#ff0000" ', f' stroke="{theme.resolve(theme.colors.primary)}" '
        )
        self.__spinner.load(svg.encode())

    @classmethod
    def __get_network_manager(cls) -> QNetworkAccessManager:
        """
        Returns:
            QNetworkAccessManager:
                The network manager that is shared by all instances, because each one
                has its own thread and connections.
        """

        if UrlImageLabel.__network_manager is None:
            UrlImageLabel.__network_manager = QNetworkAccessManager(
                QCoreApplication.instance()
            )

        return UrlImageLabel.__network_manager

    @staticmethod
    def __get_cache_file(url: str) -> Path:
        """
        Args:
            url (str): The URL of the image.

        Returns:
            Path: Path to the cache file, relative to the cache folder.
        """

        return WEB_CACHE_FOLDER / f"{sha256_hash(url.encode('utf8'))}.cache"

    def setUrl(self, url: str) -> None:
        """
        Displays the image at a URL. The spinner is shown until the download has finished,
        unless the image is cached.

        Any previously running download is cancelled before the new one is started.

        Args:
            url (str): The HTTP(S) URL of the image to display.
        """

        self.__cancel_download()

        data: Any = Cache.get_from_cache(
            UrlImageLabel.__get_cache_file(url), max_age=WEB_CACHE_MAX_AGE, default=None
        )
        if isinstance(data, bytes):
            self.__display_data(data)
            return

        qurl = QUrl(url)
        if qurl.scheme() not in ("http", "https"):
            self.__display_text(
                self.tr("Image could not be loaded."), f"Unsupported URL: '{url}'"
            )
            return

        self.log.debug(f"Downloading image from '{url}'...")
        self.setCurrentWidget(self.__spinner_widget)

        request = QNetworkRequest(qurl)
        request.setTransferTimeout(UrlImageLabel.TIMEOUT)
        reply: QNetworkReply = UrlImageLabel.__get_network_manager().get(request)
        # The reply must not outlive the widget.
        reply.setParent(self)
        reply.finished.connect(lambda: self.__on_download_finished(url, reply))
        self.__reply = reply

    def setPixmap(self, pixmap: QPixmap) -> None:
        """
        Displays an image without downloading it.

        Args:
            pixmap (QPixmap): The image to display.
        """

        self.__cancel_download()
        self.__image_label.setPixmap(pixmap)
        self.setCurrentWidget(self.__image_label)

    def setText(self, text: str) -> None:
        """
        Displays a text instead of an image, for example if there is none.

        Args:
            text (str): The localized text.
        """

        self.__cancel_download()
        self.__display_text(text)

    def clear(self) -> None:
        """
        Clears the current image (if any) and shows the spinner again.
        """

        self.__cancel_download()
        self.__image_label.setPixmap(QPixmap())
        self.setCurrentWidget(self.__spinner_widget)

    def setRounded(self, rounded: bool) -> None:
        """
        Sets whether the image should be displayed with rounded corners.

        Args:
            rounded (bool): `True` to enable rounded corners, `False` to disable.
        """

        self.__image_label.setRounded(rounded)

    def setDoubleClickable(self, double_clickable: bool) -> None:
        """
        Sets whether the image opens in a separate window when it is double-clicked.

        Args:
            double_clickable (bool): `True` to enable the window, `False` to disable.
        """

        self.__image_label.setDoubleClickable(double_clickable)

    def __cancel_download(self) -> None:
        """
        Cancels the running download, if any.
        """

        reply: Optional[QNetworkReply] = self.__reply
        # Aborting emits the signal of the reply immediately.
        self.__reply = None

        if reply is not None:
            reply.abort()

    def __on_download_finished(self, url: str, reply: QNetworkReply) -> None:
        reply.deleteLater()

        if reply is not self.__reply:
            return

        self.__reply = None

        if reply.error() is not QNetworkReply.NetworkError.NoError:
            self.log.warning(f"Failed to load '{url}': {reply.errorString()}")
            self.__display_text(
                self.tr("Image could not be loaded."), reply.errorString()
            )
            return

        data: bytes = bytes(reply.readAll().data())
        if self.__display_data(data):
            try:
                Cache.save_to_cache(UrlImageLabel.__get_cache_file(url), data)
            except OSError as ex:
                self.log.warning(f"Failed to cache '{url}': {ex}")

    def __display_data(self, data: bytes) -> bool:
        """
        Displays an image or an error if it is invalid.

        Args:
            data (bytes): The content of an image file.

        Returns:
            bool: Whether the image is valid.
        """

        pixmap = QPixmap()
        if not pixmap.loadFromData(data):
            self.log.warning("Failed to decode the image.")
            self.__display_text(self.tr("Image could not be decoded."))
            return False

        self.__image_label.setPixmap(pixmap)
        self.setCurrentWidget(self.__image_label)

        return True

    def __display_text(self, text: str, tooltip: str = "") -> None:
        """
        Args:
            text (str): The text to display.
            tooltip (str, optional): The tooltip of the text. Defaults to "".
        """

        self.__text_label.setText(text)
        self.__text_label.setToolTip(tooltip)
        self.setCurrentWidget(self.__text_label)
