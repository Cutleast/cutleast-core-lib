"""
Copyright (c) Cutleast
"""

from collections.abc import Generator
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Event, Thread
from typing import ClassVar, Optional, override

import pytest
from PySide6.QtCore import QBuffer, QIODevice, QSize, Qt
from PySide6.QtGui import QColor, QPixmap
from PySide6.QtWidgets import QLabel, QWidget
from pytest_mock import MockerFixture
from pytestqt.qtbot import QtBot

from cutleast_core_lib.core.cache.cache import Cache
from cutleast_core_lib.test.base_test import BaseTest
from cutleast_core_lib.test.utils import Utils
from cutleast_core_lib.ui.utilities.window_manager import WindowManager
from cutleast_core_lib.ui.widgets.image_label import ImageLabel
from cutleast_core_lib.ui.widgets.url_image_label import UrlImageLabel


class _ImageServer(BaseHTTPRequestHandler):
    """
    Local server that provides images.
    """

    responses: ClassVar[dict[str, bytes]] = {}
    """The content by its path. Other paths result in the error 404."""

    requests: ClassVar[list[str]] = []
    """The requested paths."""

    released: ClassVar[Event] = Event()
    """Paths that start with "/slow" are answered when this is set."""

    def do_GET(self) -> None:
        """
        Answers a request.
        """

        _ImageServer.requests.append(self.path)
        if self.path.startswith("/slow"):
            _ImageServer.released.wait(10)

        data: bytes = _ImageServer.responses.get(self.path, b"")
        try:
            self.send_response(200 if data else 404)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        except OSError:
            # The download was cancelled.
            pass

    @override
    def log_message(self, format: str, *args: object) -> None:
        pass


class TestUrlImageLabel(BaseTest):
    """
    Tests `ui.widgets.url_image_label.UrlImageLabel`.
    """

    @pytest.fixture
    def server(self, qapp: object) -> Generator[str]:
        """
        Yields:
            Generator[str]: The URL of the server.
        """

        _ImageServer.responses = {
            "/red": TestUrlImageLabel.create_image("red"),
            "/slow": TestUrlImageLabel.create_image("blue"),
            "/invalid": b"invalid",
        }
        _ImageServer.requests = []
        _ImageServer.released.clear()
        server = ThreadingHTTPServer(("127.0.0.1", 0), _ImageServer)
        Thread(target=server.serve_forever, args=(0.05,), daemon=True).start()

        yield f"http://127.0.0.1:{server.server_port}"

        _ImageServer.released.set()
        server.shutdown()
        server.server_close()

    @pytest.fixture
    def web_cache(self, tmp_path: Path) -> Generator[Cache]:
        """
        Yields:
            Generator[Cache]: An empty cache.
        """

        cache = Cache(tmp_path / "cache", "development")
        yield cache
        cache.clear_caches()
        Utils.reset_singleton(Cache)

    @pytest.fixture
    def widget(self, qtbot: QtBot) -> UrlImageLabel:
        """
        Returns:
            UrlImageLabel: The visible widget.
        """

        widget = UrlImageLabel()
        qtbot.addWidget(widget)
        widget.resize(100, 60)
        widget.show()

        return widget

    @staticmethod
    def create_image(color: str) -> bytes:
        """
        Args:
            color (str): The name of the color.

        Returns:
            bytes: An image file with 200x200 pixels.
        """

        pixmap = QPixmap(200, 200)
        pixmap.fill(QColor(color))
        buffer = QBuffer()
        buffer.open(QIODevice.OpenModeFlag.WriteOnly)
        pixmap.save(buffer, "PNG")

        return bytes(buffer.data().data())

    @staticmethod
    def get_image_label(widget: UrlImageLabel) -> ImageLabel:
        """
        Args:
            widget (UrlImageLabel): The widget.

        Returns:
            ImageLabel: The label that displays the image.
        """

        return Utils.get_private_field(widget, "image_label", ImageLabel)

    @staticmethod
    def get_color(widget: UrlImageLabel) -> str:
        """
        Args:
            widget (UrlImageLabel): The widget.

        Returns:
            str: The color at the center of the image.
        """

        return (
            TestUrlImageLabel.get_image_label(widget)
            .pixmap()
            .toImage()
            .pixelColor(20, 20)
            .name()
        )

    def test_download(
        self, widget: UrlImageLabel, server: str, web_cache: Cache, qtbot: QtBot
    ) -> None:
        """
        Tests that an image is downloaded once and scaled to the size of the widget.
        """

        # given
        image_label: ImageLabel = TestUrlImageLabel.get_image_label(widget)
        spinner: QWidget = Utils.get_private_field(widget, "spinner_widget", QWidget)

        # when
        widget.setUrl(f"{server}/red")

        # then
        assert widget.currentWidget() is spinner

        # when
        qtbot.waitUntil(lambda: widget.currentWidget() is image_label)

        # then
        qtbot.waitUntil(lambda: image_label.pixmap().size() == QSize(60, 60))
        assert TestUrlImageLabel.get_color(widget) == "#ff0000"

        # when
        widget.resize(50, 40)

        # then
        assert widget.size() == QSize(50, 48)
        qtbot.waitUntil(lambda: image_label.pixmap().size() == QSize(48, 48))

        # when
        widget.clear()
        widget.setUrl(f"{server}/red")

        # then
        assert widget.currentWidget() is image_label
        assert _ImageServer.requests == ["/red"]

    def test_cancelled_download(
        self, widget: UrlImageLabel, server: str, qtbot: QtBot
    ) -> None:
        """
        Tests that a running download neither blocks nor replaces the next image.
        """

        # given
        widget.setUrl(f"{server}/slow")
        qtbot.waitUntil(lambda: "/slow" in _ImageServer.requests)

        # when
        widget.setUrl(f"{server}/red")

        # then
        image_label: ImageLabel = TestUrlImageLabel.get_image_label(widget)
        qtbot.waitUntil(lambda: widget.currentWidget() is image_label)

        # when
        _ImageServer.released.set()
        qtbot.wait(100)

        # then
        assert TestUrlImageLabel.get_color(widget) == "#ff0000"

    def test_delete_during_download(self, server: str, qtbot: QtBot) -> None:
        """
        Tests that the widget can be deleted while an image is downloaded.
        """

        # given
        widget = UrlImageLabel()
        widget.setUrl(f"{server}/slow")
        qtbot.waitUntil(lambda: "/slow" in _ImageServer.requests)

        # when
        with qtbot.waitSignal(widget.destroyed):
            widget.deleteLater()

        # then
        _ImageServer.released.set()
        qtbot.wait(100)

    @pytest.mark.parametrize("path", ["/missing", "/invalid", None])
    def test_error(
        self,
        widget: UrlImageLabel,
        server: str,
        web_cache: Cache,
        qtbot: QtBot,
        path: Optional[str],
    ) -> None:
        """
        Tests that an error is displayed and not cached.
        """

        # given
        text_label: QLabel = Utils.get_private_field(widget, "text_label", QLabel)
        url: str = f"{server}{path}" if path is not None else "file:///C:/image.png"

        # when
        widget.setUrl(url)
        qtbot.waitUntil(lambda: widget.currentWidget() is text_label)

        # then
        assert text_label.text() == (
            "Image could not be decoded."
            if path == "/invalid"
            else "Image could not be loaded."
        )
        assert bool(text_label.toolTip()) == (path != "/invalid")
        assert not (web_cache.path / "web_cache").exists()

        # when
        widget.setText("No image")

        # then
        assert text_label.text() == "No image"
        assert text_label.toolTip() == ""

    def test_double_click(
        self, widget: UrlImageLabel, qtbot: QtBot, mocker: MockerFixture
    ) -> None:
        """
        Tests that the image is only opened by a double-click if this is enabled.
        """

        # given
        window_manager = mocker.patch.object(WindowManager, "get")
        image_label: ImageLabel = TestUrlImageLabel.get_image_label(widget)
        pixmap = QPixmap(200, 200)
        pixmap.fill(QColor("red"))
        widget.setPixmap(pixmap)

        # when
        qtbot.mouseDClick(image_label, Qt.MouseButton.LeftButton)

        # then
        window_manager.assert_not_called()

        # when
        widget.setDoubleClickable(True)
        qtbot.mouseDClick(image_label, Qt.MouseButton.LeftButton)

        # then
        window_manager.return_value.show.assert_called_once()
        assert (
            window_manager.return_value.show.call_args.args[0].windowTitle() == "200x200"
        )
