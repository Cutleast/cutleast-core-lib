"""
Copyright (c) Cutleast
"""

from typing import override

from PySide6.QtWidgets import QPushButton

from cutleast_core_lib.ui.widgets.duration_timeline import DurationTimeline

from .demo import Demo


class DurationTimelineDemo(Demo):
    """
    Shows the timeline of durations.
    """

    @override
    @classmethod
    def get_title(cls) -> str:
        return "DurationTimeline"

    @override
    def _init_sections(self) -> None:
        timeline = DurationTimeline()
        timeline.setFixedHeight(220)
        timeline.setRows(
            [
                DurationTimeline.Row(name=self.tr("First"), seconds=4),
                DurationTimeline.Row(name=self.tr("Second"), seconds=42),
                DurationTimeline.Row(name=self.tr("Third"), seconds=320),
                DurationTimeline.Row(
                    name=self.tr("Without a Time"), note=self.tr("Not running")
                ),
                DurationTimeline.Row(
                    name=self.tr("Disabled"), note=self.tr("Disabled"), enabled=False
                ),
            ],
            duration=320,
        )
        self._add_section(
            self.tr("DurationTimeline (Ctrl + Mouse Wheel Zooms)"), timeline
        )

        zoom_in_button = QPushButton(self.tr("Zoom In"))
        zoom_in_button.clicked.connect(timeline.zoomIn)
        zoom_out_button = QPushButton(self.tr("Zoom Out"))
        zoom_out_button.clicked.connect(timeline.zoomOut)
        fit_button = QPushButton(self.tr("Zoom to Fit"))
        fit_button.clicked.connect(timeline.zoomToFit)
        self._add_row(self.tr("Zoom"), zoom_in_button, zoom_out_button, fit_button)
