"""
Copyright (c) Cutleast
"""

import logging
import os
import platform
import time
from abc import abstractmethod
from argparse import Namespace
from pathlib import Path
from typing import Optional, override

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QMainWindow

from cutleast_core_lib.core.config.manager import ConfigManager
from cutleast_core_lib.core.utilities.typing_utils import AbstractBase

from .core.alerts.alert import Alert
from .core.alerts.manager import AlertManager
from .core.config.app_config import AppConfig
from .core.utilities.exception_handler import ExceptionHandler
from .core.utilities.exceptions import format_exception
from .core.utilities.exe_info import get_current_path, get_execution_info
from .core.utilities.logger import Logger
from .core.utilities.updater import Updater
from .ui.utilities.state_manager import WidgetStateManager
from .ui.utilities.tooltip_manager import TooltipManager
from .ui.utilities.window_manager import WindowManager
from .ui.widgets.stylesheet_editor import StylesheetEditorWidget


class BaseApp(QApplication, AbstractBase):
    """
    Abstract base class for the main application.
    """

    args: Namespace
    """Arguments passed to the application."""

    cur_path: Path = get_current_path()
    """
    The current path to the application (working dir in source form and executable path
    when compiled).
    """

    app_config_manager: ConfigManager[AppConfig]
    """The application configuration manager."""

    app_config: AppConfig
    """The application config."""

    data_path: Path = cur_path / "data"
    """Path to the user data folder."""

    res_path: Path = cur_path / "res"
    """Path to the application resources."""

    config_path: Path = data_path / "config"
    """Path to the user configuration folder."""

    log: logging.Logger = logging.getLogger("App")
    """The application logger."""

    logger: Logger
    """The root logger."""

    log_path: Path = data_path / "logs"
    """Path to the application logs folder."""

    main_window: QMainWindow
    """The main window of the application."""

    exception_handler: ExceptionHandler
    """The custom sys.excepthook handler redirecting exceptions to an ErrorDialog."""

    state_manager: WidgetStateManager
    """The widget state manager for saving and restoring widget states."""

    alert_manager: AlertManager
    """
    The alert manager for managing app-wide alerts like notices, warnings and errors from
    background operations.
    """

    def __init__(self, args: Namespace) -> None:
        """
        Args:
            args (Namespace): Parsed commandline arguments passed to the application.
        """

        BaseApp.__enable_opengl_composition()

        super().__init__()

        self.args = args
        self.state_manager = WidgetStateManager(self.data_path)
        self.alert_manager = AlertManager()

        self._init()

    @staticmethod
    def __enable_opengl_composition() -> None:
        """
        Makes every window use OpenGL composition from the start. The transition overlay
        of the `StackedWidget` is a `QOpenGLWidget`, and the first one that is shown
        otherwise makes Qt recreate the native windows, which visibly reopens them.

        This has to be called before the first window is created. Existing values are
        kept, so that they can still be overridden from outside for debugging.
        """

        os.environ.setdefault("QT_WIDGETS_RHI", "1")
        os.environ.setdefault("QT_WIDGETS_RHI_BACKEND", "opengl")

    @abstractmethod
    def _init(self) -> None:
        """
        Initializes application.

        ### Implementations are required to set the following before calling this method:

        - `applicationName()`: The application name.
        - `applicationVersion()`: The application version.
        """

        if self.applicationVersion() != "development":
            self.setApplicationDisplayName(
                f"{self.applicationName()} v{self.applicationVersion()}"
            )
        else:
            self.setApplicationDisplayName(self.applicationName())

        self.app_config_manager = self._init_app_config_manager()
        self.app_config = self.app_config_manager.config

        log_file: Path = self.log_path / time.strftime(self.app_config.log_file_name)
        self.logger = Logger(
            log_file, self.app_config.log_format, self.app_config.log_date_format
        )
        self.logger.setLevel(self.app_config.log_level)
        self.exception_handler = ExceptionHandler(self)
        self.main_window = self._init_main_window()

        TooltipManager(self)
        WindowManager()

        self._log_basic_info()
        self.log.info("App started.")

        compiled: bool = get_execution_info()[1]
        if not compiled:
            style_editor_window = StylesheetEditorWidget()
            style_editor_window.setWindowTitle(self.tr("Stylesheet Editor"))
            style_editor_window.setWindowFlag(Qt.WindowType.Window, True)
            style_editor_window.resize(1400, 800)
            WidgetStateManager.get().register_geometry(
                "stylesheet_editor", style_editor_window
            )
            WindowManager.get().show(style_editor_window)

    @abstractmethod
    def _init_app_config_manager(self) -> ConfigManager[AppConfig]:
        """
        Initializes the application configuration manager.

        Returns:
            ConfigManager[AppConfig]: The application configuration manager.
        """

    @abstractmethod
    def _init_main_window(self) -> QMainWindow:
        """
        Initializes the main window of the application.

        Returns:
            QMainWindow: The main window of the application.
        """

    def _log_basic_info(self) -> None:
        """
        Logs basic information.
        """

        cmd: list[str]
        compiled: bool
        cmd, compiled = get_execution_info()
        width = 100
        log_title = f" {self.applicationName()} ".center(width, "=")
        self.log.info(f"\n{'=' * width}\n{log_title}\n{'=' * width}")
        self.log.info(f"Program Version: {self.applicationVersion()}")
        self.log.debug(f"Executed command: {cmd}")
        self.log.info(f"Frozen/compiled: {compiled}")
        self.log.debug(f"Current Path: {self.cur_path}")
        self.log.debug(f"Resource Path: {self.res_path}")
        self.log.debug(f"Data Path: {self.data_path}")
        self.log.debug(f"Log Path: {self.log_path}")
        self.log.info(
            "Detected Platform: "
            f"{platform.system()} {platform.version()} {platform.architecture()[0]}"
        )

    def check_for_updates(self) -> None:
        """
        Runs the updater if `get_repo_name()`, `get_repo_branch()` and
        `get_repo_owner()` do not return None.
        """

        repo_name: Optional[str] = self.get_repo_name()
        repo_branch: Optional[str] = self.get_repo_branch()
        repo_owner: Optional[str] = self.get_repo_owner()

        if not repo_name or not repo_branch or not repo_owner:
            return

        try:
            Updater(repo_name, repo_branch, repo_owner, self.applicationVersion()).run()
        except Exception as ex:
            self.log.warning(f"Failed to check for updates: {ex}", exc_info=ex)
            AlertManager.get().add_alert(
                Alert(
                    severity=Alert.Severity.Warning,
                    title=self.tr("Failed to check for updates"),
                    details=format_exception(ex),
                )
            )

    @override
    def exec(self, show_main_window: bool = True) -> int:  # type: ignore
        """
        Executes application and shows main window.

        Args:
            show_main_window (bool, optional):
                Whether to show the main window. Defaults to True.

        Returns:
            int: Application return code.
        """

        self.check_for_updates()

        if show_main_window:
            self.main_window.show()

        retcode: int = super().exec()

        self.state_manager.save()
        self._shutdown()
        self.clean()

        self.log.info("Exiting application...")

        return retcode

    @override
    def exit(self, retcode: int = 0) -> bool:  # type: ignore
        """
        Exits application.

        Returns:
            bool: Whether the application was exited or the user chose to cancel.
        """

        if self.main_window.close():
            super().exit(retcode)
            return True

        return False

    def _shutdown(self) -> None:
        """
        Shuts down the application. This is called immediately before the cleanup.
        """

    def clean(self) -> None:
        """
        Cleans up and exits application.
        """

        self.log.info("Cleaning...")

        # Clean up log files
        self.logger.clean_log_folder(
            self.log_path,
            self.app_config.log_file_name,
            self.app_config.log_num_of_files,
        )

    @classmethod
    @abstractmethod
    def get_repo_owner(cls) -> Optional[str]:
        """
        Returns:
            Optional[str]: GitHub repository owner.
        """

    @classmethod
    @abstractmethod
    def get_repo_name(cls) -> Optional[str]:
        """
        Returns:
            Optional[str]: GitHub repository name.
        """

    @classmethod
    @abstractmethod
    def get_repo_branch(cls) -> Optional[str]:
        """
        Returns:
            Optional[str]: GitHub repository branch.
        """
