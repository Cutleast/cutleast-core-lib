"""
Copyright (c) Cutleast
"""

import os
import sys
import tempfile
from pathlib import Path

from gallery_window import GalleryWindow
from PySide6.QtWidgets import QApplication

from cutleast_core_lib.core.alerts.manager import AlertManager
from cutleast_core_lib.ui.theme.manager import ThemeManager
from cutleast_core_lib.ui.utilities.state_manager import WidgetStateManager
from cutleast_core_lib.ui.utilities.tooltip_manager import TooltipManager
from cutleast_core_lib.ui.utilities.window_manager import WindowManager


def main() -> None:
    """
    Runs the gallery.
    """

    # Same as in `BaseApp`: Without OpenGL composition from the start, Qt recreates the
    # native windows as soon as the first OpenGL widget is shown, e.g. the transition
    # overlay of the `StackedWidget`.
    os.environ.setdefault("QT_WIDGETS_RHI", "1")
    os.environ.setdefault("QT_WIDGETS_RHI_BACKEND", "opengl")

    app = QApplication(sys.argv)
    app.setApplicationName("Core Lib Gallery")
    app.setApplicationVersion("1.0.0")

    # The widgets require these singletons. The states are never saved, so the folder is
    # never created.
    ThemeManager(app, GalleryWindow.ACCENT_COLORS[0])
    TooltipManager(app)
    WindowManager()
    AlertManager()
    WidgetStateManager(Path(tempfile.gettempdir()) / "core-lib-gallery")

    window = GalleryWindow()
    window.resize(1200, 800)
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
