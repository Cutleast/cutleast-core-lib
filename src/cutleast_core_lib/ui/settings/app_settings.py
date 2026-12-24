"""
Copyright (c) Cutleast
"""

from typing import Optional, override

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QGroupBox,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from cutleast_core_lib.core.cache.cache import Cache
from cutleast_core_lib.core.config.app_config import AppConfig
from cutleast_core_lib.core.config.exceptions import ConfigValidationError
from cutleast_core_lib.core.config.manager import ConfigManager
from cutleast_core_lib.core.config.validation_utils import ValidationUtils
from cutleast_core_lib.core.filesystem.scanner import DirectoryScanner
from cutleast_core_lib.core.utilities.formatter import Formatter
from cutleast_core_lib.core.utilities.logger import Logger
from cutleast_core_lib.ui.theme.ui_mode import UiMode

from ..widgets.color_edit import ColorLineEdit
from ..widgets.enum_dropdown import EnumDropdown
from ..widgets.form_grid_layout import FormGridLayout
from ..widgets.spin_box import SpinBox
from .settings_page import SettingsPage


class AppSettings(SettingsPage[AppConfig]):
    """
    Page for application settings.
    """

    _cache: Optional[Cache]

    _vlayout: QVBoxLayout
    _basic_flayout: FormGridLayout
    __logs_num_box: QSpinBox
    __log_level_box: EnumDropdown[Logger.Level]
    __log_visible: QCheckBox
    __accent_color_entry: ColorLineEdit
    __ui_mode_box: EnumDropdown[UiMode]
    __clear_cache_button: QPushButton

    @override
    def __init__(self, config_manager: ConfigManager[AppConfig]) -> None:
        self._cache = Cache.get_optional()

        super().__init__(config_manager)

        self.__logs_num_box.valueChanged.connect(lambda _: self.changed_signal.emit())
        self.__logs_num_box.valueChanged.connect(
            lambda _: self.restart_required_signal.emit()
        )
        self.__log_level_box.currentValueChanged.connect(
            lambda _: self.changed_signal.emit()
        )
        self.__log_level_box.currentValueChanged.connect(
            lambda _: self.restart_required_signal.emit()
        )
        self.__log_visible.stateChanged.connect(lambda _: self.changed_signal.emit())
        self.__log_visible.stateChanged.connect(
            lambda _: self.restart_required_signal.emit()
        )
        self.__accent_color_entry.textChanged.connect(
            lambda _: self.changed_signal.emit()
        )
        self.__accent_color_entry.textChanged.connect(
            lambda _: self.theme_update_required_signal.emit()
        )
        self.__ui_mode_box.currentValueChanged.connect(
            lambda _: self.changed_signal.emit()
        )
        self.__ui_mode_box.currentValueChanged.connect(
            lambda _: self.theme_update_required_signal.emit()
        )

        self.__clear_cache_button.setVisible(self._cache is not None)
        self.__clear_cache_button.clicked.connect(self.__clear_cache)

    @override
    def _init_ui(self) -> None:
        scroll_widget = QWidget()
        self.setWidget(scroll_widget)

        self._vlayout = QVBoxLayout()
        self._vlayout.setAlignment(Qt.AlignmentFlag.AlignTop)
        scroll_widget.setLayout(self._vlayout)

        self.__init_basic_settings()

    def __init_basic_settings(self) -> None:
        basic_group = QGroupBox(self.tr("Basic App Settings"))
        self._vlayout.addWidget(basic_group)
        self._basic_flayout = FormGridLayout()
        self._basic_flayout.setContentsMargins(0, -1, 0, -1)
        basic_group.setLayout(self._basic_flayout)

        self.__logs_num_box = SpinBox()
        self.__logs_num_box.setRange(-1, 100)
        self.__logs_num_box.setValue(self._config.log_num_of_files)
        self._basic_flayout.addRow(
            "*" + self.tr("Number of newest log files to keep"), self.__logs_num_box
        )

        self.__log_level_box = EnumDropdown(Logger.Level, self._config.log_level)
        self._basic_flayout.addRow("*" + self.tr("Log Level"), self.__log_level_box)

        self.__log_visible = QCheckBox()
        self.__log_visible.setChecked(self._config.log_visible)
        self._basic_flayout.addRow(
            "*" + self.tr("Display log at the bottom of the main window"),
            self.__log_visible,
        )

        self.__accent_color_entry = ColorLineEdit(
            [self._config.__class__.get_default_value("accent_color", str)]
        )
        self.__accent_color_entry.setText(self._config.accent_color)
        self._basic_flayout.addRow(self.tr("Accent Color"), self.__accent_color_entry)

        self.__ui_mode_box = EnumDropdown(UiMode, self._config.ui_mode)
        self._basic_flayout.addRow(self.tr("UI Mode"), self.__ui_mode_box)

        self.__clear_cache_button = QPushButton(self.tr("Clear Cache"))
        self.__clear_cache_button.setProperty("destructive", True)
        self.__clear_cache_button.setEnabled(
            self._cache is not None and self._cache.path.is_dir()
        )
        if self._cache is not None and self._cache.path.is_dir():
            cache_size: int = DirectoryScanner.get_folder_size(self._cache.path)
            self.__clear_cache_button.setText(
                self.__clear_cache_button.text()
                + f" ({Formatter.scale_value(cache_size)})"
            )
        self._basic_flayout.addRow(self.__clear_cache_button)

    def __clear_cache(self) -> None:
        if self._cache is None:
            return

        self._cache.clear_caches()
        self.__clear_cache_button.setText(self.tr("Clear Cache"))
        self.__clear_cache_button.setEnabled(False)

    @override
    def validate(self) -> None:
        accent_color: str = self.__accent_color_entry.text().strip()

        if not ValidationUtils.is_valid_hex_color(accent_color):
            raise ConfigValidationError(
                self.tr("Accent color must be a valid hexadecimal color code!")
            )

    @override
    def apply(self) -> None:
        with self._config_manager.edit():
            self._config.log_num_of_files = self.__logs_num_box.value()
            self._config.log_level = self.__log_level_box.getCurrentValue()
            self._config.log_visible = self.__log_visible.isChecked()
            self._config.accent_color = self.__accent_color_entry.text()
            self._config.ui_mode = self.__ui_mode_box.getCurrentValue()
