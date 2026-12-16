"""
Copyright (c) Cutleast
"""

import pytest
from PySide6.QtCore import QPoint, Qt
from pytestqt.exceptions import capture_exceptions
from pytestqt.qtbot import QtBot

from cutleast_core_lib.test.base_test import BaseTest
from cutleast_core_lib.ui.theme.manager import ThemeManager
from cutleast_core_lib.ui.widgets.duration_timeline import DurationTimeline


class TestDurationTimeline(BaseTest):
    """
    Tests `ui.widgets.duration_timeline.DurationTimeline`.
    """

    @pytest.fixture
    def widget(self, qtbot: QtBot, _theme_manager: ThemeManager) -> DurationTimeline:
        """
        Fixture to create and provide a DurationTimeline instance for tests.
        """

        timeline = DurationTimeline()
        qtbot.addWidget(timeline)
        timeline.resize(900, 300)
        timeline.setRows(
            [
                DurationTimeline.Row(name="First", seconds=0),
                DurationTimeline.Row(name="Second", seconds=200),
                DurationTimeline.Row(name="Third", note="Disabled", enabled=False),
            ],
            200,
        )
        timeline.show()
        return timeline

    @pytest.mark.parametrize(
        "seconds, expected",
        [
            (0, "0:00"),
            (14.4, "0:14"),
            (59.6, "1:00"),
            (319.6, "5:20"),
            (3920, "1:05:20"),
        ],
    )
    def test_format_seconds(self, seconds: float, expected: str) -> None:
        """
        Test that times are formatted as minutes and seconds.
        """

        assert DurationTimeline.formatSeconds(seconds) == expected

    def test_click(self, widget: DurationTimeline, qtbot: QtBot) -> None:
        """
        Test that a click selects a row and a click below the rows does nothing.
        """

        # given
        y: int = DurationTimeline.HEADER_HEIGHT + DurationTimeline.ROW_HEIGHT + 5

        # when
        with qtbot.waitSignal(widget.currentRowChanged):
            qtbot.mouseClick(
                widget.viewport(), Qt.MouseButton.LeftButton, pos=QPoint(20, y)
            )
        qtbot.mouseClick(
            widget.viewport(), Qt.MouseButton.LeftButton, pos=QPoint(20, 280)
        )

        # then
        assert widget.currentRow() == 1

    def test_arrow_keys(self, widget: DurationTimeline, qtbot: QtBot) -> None:
        """
        Test that the arrow keys move the selection and stop at the last row.
        """

        # when
        for _ in range(5):
            qtbot.keyClick(widget, Qt.Key.Key_Down)

        # then
        assert widget.currentRow() == 2

    def test_zoom(self, widget: DurationTimeline) -> None:
        """
        Test that the whole time fits by default and that zooming in allows to scroll.
        """

        # given
        scroll_bar = widget.horizontalScrollBar()

        # then
        assert scroll_bar.maximum() == 0

        # when
        widget.zoomIn()

        # then
        assert scroll_bar.maximum() > 0

        # when
        widget.zoomOut()
        widget.zoomOut()

        # then
        assert scroll_bar.maximum() == 0

    def test_any_size(self, widget: DurationTimeline, qtbot: QtBot) -> None:
        """
        Test that the scroll bars do not toggle each other endlessly and that everything
        can be painted at any size.
        """

        with capture_exceptions() as exceptions:
            DurationTimeline().grab()
            for zoomed in (False, True):
                if zoomed:
                    widget.zoomIn()
                for width in range(10, 500, 11):
                    for height in (10, 60, 98, 110, 150):
                        widget.resize(width, height)
                        qtbot.wait(0)
                        widget.grab()

        assert exceptions == []
