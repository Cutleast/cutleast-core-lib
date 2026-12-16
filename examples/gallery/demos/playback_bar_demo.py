"""
Copyright (c) Cutleast
"""

from typing import override

from PySide6.QtWidgets import QLabel

from cutleast_core_lib.ui.widgets.playback_bar import PlaybackBar

from .demo import Demo


class PlaybackBarDemo(Demo):
    """
    Shows the controls for animations.
    """

    @override
    @classmethod
    def get_title(cls) -> str:
        return "PlaybackBar"

    @override
    def _init_sections(self) -> None:
        bar = PlaybackBar()
        bar.setFrameCount(120)
        bar.setFrameRate(24)

        label = QLabel(self.tr("Current frame: {0}").format(0))
        bar.frameChanged.connect(
            lambda frame: label.setText(self.tr("Current frame: {0}").format(frame))
        )
        self._add_section("PlaybackBar", bar, label)
