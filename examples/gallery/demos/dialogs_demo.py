"""
Copyright (c) Cutleast
"""

import time
from collections.abc import Callable
from typing import override

from PySide6.QtWidgets import QApplication, QLabel, QPushButton
from semantic_version import Version

from cutleast_core_lib.core.multithreading.progress import ProgressUpdate
from cutleast_core_lib.core.utilities.exceptions import TaskCancelledError
from cutleast_core_lib.ui.progress.dialog import ProgressDialog
from cutleast_core_lib.ui.progress.display import ProgressDisplay
from cutleast_core_lib.ui.utilities.window_manager import WindowManager
from cutleast_core_lib.ui.widgets.about_dialog import AboutDialog
from cutleast_core_lib.ui.widgets.error_dialog import ErrorDialog
from cutleast_core_lib.ui.widgets.extended_window import ExtendedWindow
from cutleast_core_lib.ui.widgets.log_window import LogWindow
from cutleast_core_lib.ui.widgets.stylesheet_editor import StylesheetEditorWidget
from cutleast_core_lib.ui.widgets.updater_dialog import UpdaterDialog

from .demo import Demo


class DialogsDemo(Demo):
    """
    Shows dialogs and windows.
    """

    URL: str = "https://github.com/Cutleast/cutleast-core-lib"
    """The download URL of the updater dialog."""

    TASK_STEPS: int = 100
    """Number of steps of the simulated task."""

    @override
    @classmethod
    def get_title(cls) -> str:
        return QApplication.translate("DialogsDemo", "Dialogs & Windows")

    @override
    def _init_sections(self) -> None:
        self.__add_dialog("AboutDialog", self.__open_about_dialog)
        self.__add_dialog("ErrorDialog", self.__open_error_dialog)
        self.__add_dialog("ProgressDialog", self.__open_progress_dialog)
        self.__add_dialog("UpdaterDialog", self.__open_updater_dialog)
        self.__add_dialog("ExtendedWindow", self.__open_extended_window)
        self.__add_dialog("LogWindow", self.__open_log_window)
        self.__add_dialog("StylesheetEditorWidget", self.__open_stylesheet_editor)

    def __add_dialog(self, title: str, open_function: Callable[[], None]) -> None:
        """
        Adds a section with a button that opens a dialog.

        Args:
            title (str): Title of the section.
            open_function (Callable[[], None]): Opens the dialog.
        """

        button = QPushButton(self.tr("Open..."))
        button.clicked.connect(lambda: open_function())
        self._add_row(title, button)

    def __open_about_dialog(self) -> None:
        """
        Opens the about dialog.
        """

        AboutDialog(
            app_license="MIT",
            licenses={"PySide6": "https://doc.qt.io/qtforpython-6/licenses.html"},
            parent=self,
        ).exec()

    def __open_error_dialog(self) -> None:
        """
        Opens the error dialog.
        """

        ErrorDialog(
            parent=self,
            title=self.tr("Error"),
            text=self.tr("Something went wrong!"),
            details="Traceback (most recent call last):\nValueError: Example",
        ).exec()

    def __open_progress_dialog(self) -> None:
        """
        Runs a simulated task in the progress dialog.
        """

        try:
            ProgressDialog(self.__run_task, self).run()
        except TaskCancelledError:
            # The user cancelled the task, so there is nothing to do.
            return

    def __run_task(self, display: ProgressDisplay) -> None:
        """
        Simulates a task with two progress bars. Runs in a background thread.

        Args:
            display (ProgressDisplay): The display that shows the progress.
        """

        for step in range(DialogsDemo.TASK_STEPS + 1):
            display.updateMainProgress(
                ProgressUpdate(
                    status_text=self.tr("Processing item {0}...").format(step),
                    value=step,
                    maximum=DialogsDemo.TASK_STEPS,
                )
            )
            display.updateProgress(
                1,
                ProgressUpdate(
                    status_text=self.tr("Current item"), value=step % 10, maximum=10
                ),
            )
            time.sleep(0.05)

    def __open_updater_dialog(self) -> None:
        """
        Opens the updater dialog, which opens itself when it is created.
        """

        UpdaterDialog(
            installed_version=Version("1.0.0"),
            latest_version=Version("1.1.0"),
            changelog=self.tr("## 1.1.0\n- Add a gallery"),
            download_url=DialogsDemo.URL,
        )

    def __open_extended_window(self) -> None:
        """
        Opens a window with a widget in its title bar.
        """

        window = ExtendedWindow()
        window.setWindowTitle("ExtendedWindow")
        window.titleBar().addWidget(QPushButton(self.tr("Button in the Title Bar")))
        window.setCentralWidget(QLabel(self.tr("Content")))
        window.resize(600, 300)
        WindowManager.get().show(window)

    def __open_log_window(self) -> None:
        """
        Opens the log window.
        """

        WindowManager.get().show(LogWindow("[INFO] The app was started."))

    def __open_stylesheet_editor(self) -> None:
        """
        Opens the stylesheet editor.
        """

        editor = StylesheetEditorWidget()
        editor.setWindowTitle("StylesheetEditorWidget")
        editor.resize(1200, 700)
        WindowManager.get().show(editor)
