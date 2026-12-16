"""
Copyright (c) Cutleast
"""

import tempfile
from pathlib import Path
from typing import override

from PySide6.QtWidgets import QApplication, QLabel

from cutleast_core_lib.core.config.app_config import AppConfig
from cutleast_core_lib.core.config.manager import ConfigManager
from cutleast_core_lib.ui.settings.app_settings import AppSettings

from .demo import Demo


class SettingsDemo(Demo):
    """
    Shows the settings page that is included in all apps.
    """

    @override
    @classmethod
    def get_title(cls) -> str:
        return QApplication.translate("SettingsDemo", "Settings")

    @override
    def _init_sections(self) -> None:
        # The settings are never saved, so the folder is never created.
        config_path: Path = Path(tempfile.gettempdir()) / "core-lib-gallery"
        config_manager = ConfigManager(AppConfig, config_path, self)

        hint_label = QLabel(self.tr("Changes have no effect in the gallery."))
        hint_label.setProperty("secondary", True)
        settings = AppSettings(config_manager)
        settings.setMinimumHeight(240)
        self._add_section("AppSettings", hint_label, settings)
