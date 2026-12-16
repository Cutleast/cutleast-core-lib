"""
Copyright (c) Cutleast
"""

from typing import override

from PySide6.QtWidgets import QApplication, QProgressBar

from cutleast_core_lib.core.multithreading.progress import ProgressUpdate
from cutleast_core_lib.ui.progress.bar import ProgressBarWidget
from cutleast_core_lib.ui.progress.spinner import SpinnerWidget
from cutleast_core_lib.ui.progress.spinner_display import SpinnerDisplayWidget
from cutleast_core_lib.ui.progress.widget import ProgressWidget

from .demo import Demo


class ProgressDemo(Demo):
    """
    Shows the progress of running tasks. The `ProgressDialog` is part of the
    `DialogsDemo`.
    """

    @override
    @classmethod
    def get_title(cls) -> str:
        return QApplication.translate("ProgressDemo", "Progress")

    @override
    def _init_sections(self) -> None:
        self._add_section(
            self.tr("QProgressBar (Determinate, Indeterminate, Failed)"),
            ProgressDemo.__create_progress_bar(value=60, maximum=100),
            ProgressDemo.__create_progress_bar(value=0, maximum=0),
            ProgressDemo.__create_progress_bar(value=60, maximum=100, failed=True),
        )

        update = ProgressUpdate(
            status_text=self.tr("Copying files..."), value=60, maximum=100
        )

        progress_bar_widget = ProgressBarWidget()
        progress_bar_widget.updateProgress(update)
        self._add_section("ProgressBarWidget", progress_bar_widget)

        progress_widget = ProgressWidget()
        progress_widget.updateMainProgress(update)
        for number in range(1, 4):
            progress_widget.updateProgress(
                number,
                ProgressUpdate(
                    status_text=self.tr("Worker {0}").format(number),
                    value=number,
                    maximum=4,
                ),
            )
        self._add_section("ProgressWidget", progress_widget)

        spinner = SpinnerWidget()
        spinner.setText(self.tr("Loading..."))
        self._add_section("SpinnerWidget", spinner)

        spinner_display = SpinnerDisplayWidget()
        spinner_display.updateMainProgress(update)
        self._add_section("SpinnerDisplayWidget", spinner_display)

    @staticmethod
    def __create_progress_bar(
        value: int, maximum: int, failed: bool = False
    ) -> QProgressBar:
        """
        Creates a progress bar.

        Args:
            value (int): The current value.
            maximum (int): The maximum value or 0 for an indeterminate progress.
            failed (bool, optional):
                Whether the progress bar shows a failure. Defaults to False.

        Returns:
            QProgressBar: The progress bar.
        """

        progress_bar = QProgressBar()
        progress_bar.setTextVisible(False)
        progress_bar.setMaximum(maximum)
        progress_bar.setValue(value)
        progress_bar.setProperty("failed", failed)

        return progress_bar
