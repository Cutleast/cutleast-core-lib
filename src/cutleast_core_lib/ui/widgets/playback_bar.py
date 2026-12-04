"""
Copyright (c) Cutleast
"""

from typing import Optional

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtWidgets import QHBoxLayout, QLabel, QSlider, QToolButton, QWidget

from ..utilities.icon_provider import IconProvider


class PlaybackBar(QWidget):
    """
    Controls for stepping through and playing frames: first/previous, play/pause and
    next buttons, a frame slider and a status text such as "Frame 12 / 36 · 30 fps".
    Playback loops at the frame rate.

    Styled through the `playback_bar` object name.
    """

    frameChanged = Signal(int)
    """
    Signal emitted when the shown frame changes through the controls or playback.

    Args:
        int: Index of the frame.
    """

    __frame_count: int
    __frame_rate: float
    __timer: QTimer
    __play_button: QToolButton
    __slider: QSlider
    __label: QLabel

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        """
        Args:
            parent (Optional[QWidget], optional): Parent widget. Defaults to None.
        """

        super().__init__(parent)

        self.__frame_count = 0
        self.__frame_rate = 24.0
        self.__timer = QTimer(self)
        self.__timer.timeout.connect(self.__advance)
        self.setObjectName("playback_bar")
        self.__init_ui()

    def __init_ui(self) -> None:
        """
        Initializes the user interface.
        """

        hlayout = QHBoxLayout(self)
        hlayout.setContentsMargins(8, 4, 8, 4)
        hlayout.setSpacing(4)

        previous_button = self.__create_button(
            "mdi6.skip-previous", self.tr("Previous frame")
        )
        previous_button.clicked.connect(lambda: self.__step(-1))
        hlayout.addWidget(previous_button)

        self.__play_button = self.__create_button("mdi6.play", self.tr("Play"))
        self.__play_button.setCheckable(True)
        self.__play_button.toggled.connect(self.__set_playing)
        hlayout.addWidget(self.__play_button)

        next_button = self.__create_button("mdi6.skip-next", self.tr("Next frame"))
        next_button.clicked.connect(lambda: self.__step(1))
        hlayout.addWidget(next_button)

        self.__slider = QSlider(Qt.Orientation.Horizontal)
        self.__slider.setMinimum(0)
        self.__slider.valueChanged.connect(self.__on_slider_changed)
        hlayout.addWidget(self.__slider, stretch=1)

        self.__label = QLabel()
        hlayout.addSpacing(12)
        hlayout.addWidget(self.__label)

        self.setFrameCount(0)

    def __create_button(self, icon_name: str, tool_tip: str) -> QToolButton:
        """
        Args:
            icon_name (str): Name of a qtawesome icon.
            tool_tip (str): Tool tip of the button.

        Returns:
            QToolButton: A flat icon button.
        """

        button = QToolButton()
        button.setAutoRaise(True)
        button.setToolTip(tool_tip)
        IconProvider.bind_qta_icon(button, button.setIcon, icon_name)

        return button

    def setFrameCount(self, frame_count: int) -> None:
        """
        Sets the number of frames and goes to the first one.

        Args:
            frame_count (int): Number of frames.
        """

        self.__play_button.setChecked(False)
        self.__frame_count = frame_count
        self.__slider.blockSignals(True)
        self.__slider.setMaximum(max(frame_count - 1, 0))
        self.__slider.setValue(0)
        self.__slider.blockSignals(False)
        self.setEnabled(frame_count > 0)
        self.__update_label()

    def setFrameRate(self, frame_rate: float) -> None:
        """
        Args:
            frame_rate (float): Frames per second used for playback.
        """

        self.__frame_rate = max(frame_rate, 1.0)
        self.__update_label()

    def setFrame(self, frame: int) -> None:
        """
        Shows a frame without emitting `frameChanged`.

        Args:
            frame (int): Index of the frame.
        """

        self.__slider.blockSignals(True)
        self.__slider.setValue(frame)
        self.__slider.blockSignals(False)
        self.__update_label()

    def frame(self) -> int:
        """
        Returns:
            int: Index of the shown frame.
        """

        return self.__slider.value()

    def __update_label(self) -> None:
        """
        Updates the status text.
        """

        if self.__frame_count == 0:
            self.__label.setText("")
            return

        self.__label.setText(
            self.tr("Frame {0} / {1} · {2:g} fps").format(
                self.__slider.value() + 1, self.__frame_count, self.__frame_rate
            )
        )

    def __on_slider_changed(self, frame: int) -> None:
        """
        Args:
            frame (int): Index of the frame chosen with the slider.
        """

        self.__update_label()
        self.frameChanged.emit(frame)

    def __step(self, offset: int) -> None:
        """
        Moves by frames, wrapping around.

        Args:
            offset (int): Number of frames to move.
        """

        if self.__frame_count:
            self.__slider.setValue((self.__slider.value() + offset) % self.__frame_count)

    def __set_playing(self, playing: bool) -> None:
        """
        Starts or stops playback.

        Args:
            playing (bool): Whether to play.
        """

        IconProvider.bind_qta_icon(
            self.__play_button,
            self.__play_button.setIcon,
            "mdi6.pause" if playing else "mdi6.play",
        )
        if playing and self.__frame_count > 1:
            self.__timer.start(int(1000 / self.__frame_rate))
        else:
            self.__timer.stop()

    def __advance(self) -> None:
        """
        Shows the next frame during playback.
        """

        self.__step(1)
