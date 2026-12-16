"""
Copyright (c) Cutleast
"""

from typing import override

from cutleast_core_lib.ui.widgets.timeline_view import TimelineView

from .demo import Demo


class TimelineViewDemo(Demo):
    """
    Shows the timeline of layers over frames.
    """

    @override
    @classmethod
    def get_title(cls) -> str:
        return "TimelineView"

    @override
    def _init_sections(self) -> None:
        view = TimelineView()
        view.setFixedHeight(180)
        view.setTimeline(
            [
                TimelineView.Layer(self.tr("Scripts"), markers=[0, 24]),
                TimelineView.Layer(self.tr("Text"), spans=[(0, 11), (12, 47)]),
                TimelineView.Layer(self.tr("Background"), spans=[(0, 47)]),
            ],
            frame_count=48,
        )
        view.setCurrentFrame(0)
        self._add_section("TimelineView", view)
