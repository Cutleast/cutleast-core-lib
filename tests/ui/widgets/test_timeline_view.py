"""
Copyright (c) Cutleast
"""

import shiboken6
from PySide6.QtCore import QCoreApplication, QEvent, QPoint, QPointF, Qt
from PySide6.QtGui import QMouseEvent
from PySide6.QtWidgets import QApplication, QWidget
from pytestqt.exceptions import capture_exceptions
from pytestqt.qtbot import QtBot

from cutleast_core_lib.core.utilities.typing_utils import not_none
from cutleast_core_lib.test.base_test import BaseTest
from cutleast_core_lib.ui.theme.manager import ThemeManager
from cutleast_core_lib.ui.widgets.timeline_view import TimelineView


class TestTimelineView(BaseTest):
    """
    Tests `ui.widgets.timeline_view.TimelineView`.
    """

    def test_theme_change_after_deletion(self, _theme_manager: ThemeManager) -> None:
        """
        Tests that a deleted view does not react to theme changes.

        Args:
            _theme_manager (ThemeManager): The theme manager.
        """

        # given
        view = TimelineView()
        view.deleteLater()
        QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete.value)
        assert not shiboken6.isValid(view)

        # when
        with capture_exceptions() as exceptions:
            _theme_manager.theme_changed.emit(_theme_manager.theme)

        # then
        assert exceptions == []

    def test_drag_playhead(self, qtbot: QtBot, _theme_manager: ThemeManager) -> None:
        """
        Tests that dragging with the left mouse button moves the playhead.

        Args:
            qtbot (QtBot): The Qt bot.
            _theme_manager (ThemeManager): The theme manager.
        """

        # given
        view = TimelineView()
        qtbot.addWidget(view)
        view.resize(600, 200)
        view.setTimeline([TimelineView.Layer("Layer", spans=[(0, 9)])], 10)
        view.show()
        canvas: QWidget = not_none(view.widget())
        name_width: int = TimelineView._Canvas.NAME_WIDTH
        frame_width: int = TimelineView._Canvas.FRAME_WIDTH
        y: int = TimelineView._Canvas.HEADER_HEIGHT // 2
        frames: list[int] = []
        view.frameClicked.connect(frames.append)

        def send(kind: QEvent.Type, x: int, buttons: Qt.MouseButton) -> None:
            event = QMouseEvent(
                kind,
                QPointF(x, y),
                QPointF(canvas.mapToGlobal(QPoint(x, y))),
                Qt.MouseButton.LeftButton,
                buttons,
                Qt.KeyboardModifier.NoModifier,
            )
            QApplication.sendEvent(canvas, event)

        # when
        send(
            QEvent.Type.MouseButtonPress,
            name_width + 2 * frame_width + 1,
            Qt.MouseButton.LeftButton,
        )
        send(
            QEvent.Type.MouseMove,
            name_width + 7 * frame_width + 1,
            Qt.MouseButton.LeftButton,
        )
        send(
            QEvent.Type.MouseMove,
            name_width + 50 * frame_width,
            Qt.MouseButton.LeftButton,
        )
        send(
            QEvent.Type.MouseButtonRelease,
            name_width + 50 * frame_width,
            Qt.MouseButton.NoButton,
        )
        send(QEvent.Type.MouseMove, name_width + 1, Qt.MouseButton.NoButton)

        # then
        assert view.currentFrame() == 9
        assert frames == [2, 7, 9]
