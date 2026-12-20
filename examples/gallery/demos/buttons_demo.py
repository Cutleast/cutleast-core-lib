"""
Copyright (c) Cutleast
"""

from typing import override

from PySide6.QtWidgets import QApplication, QPushButton

from cutleast_core_lib.ui.utilities.icon_provider import IconProvider
from cutleast_core_lib.ui.widgets.copy_button import CopyButton
from cutleast_core_lib.ui.widgets.icon_button import IconButton
from cutleast_core_lib.ui.widgets.link_button import LinkButton

from .demo import Demo


class ButtonsDemo(Demo):
    """
    Shows buttons.
    """

    URL: str = "https://github.com/Cutleast/cutleast-core-lib"
    """The URL that is opened by the link button."""

    @override
    @classmethod
    def get_title(cls) -> str:
        return QApplication.translate("ButtonsDemo", "Buttons")

    @override
    def _init_sections(self) -> None:
        self._add_row(self.tr("Regular"), *self.__create_variants())
        self._add_row(self.tr("Transparent"), *self.__create_variants(transparent=True))
        self._add_row(self.tr("Disabled"), *self.__create_variants(enabled=False))

        checkable_button = QPushButton(self.tr("Checkable"))
        checkable_button.setCheckable(True)
        checkable_button.setChecked(True)
        folder_button = QPushButton(self.tr("Open Folder..."))
        IconProvider.bind_qta_icon(
            folder_button, folder_button.setIcon, "mdi6.folder-open"
        )
        self._add_row(
            self.tr("Checkable and With Icon"), checkable_button, folder_button
        )

        icon_button = IconButton()
        icon_button.setToolTip(self.tr("Settings"))
        IconProvider.bind_qta_icon(icon_button, icon_button.setIcon, "mdi6.cog")
        self._add_row("IconButton", icon_button)
        self._add_row("CopyButton", CopyButton())
        self._add_row(
            "LinkButton", LinkButton(ButtonsDemo.URL, self.tr("Open on GitHub"))
        )

    def __create_variants(
        self, transparent: bool = False, enabled: bool = True
    ) -> list[QPushButton]:
        """
        Creates a default, a primary and a destructive button.

        Args:
            transparent (bool, optional):
                Whether the buttons are transparent. Defaults to False.
            enabled (bool, optional): Whether the buttons are enabled. Defaults to True.

        Returns:
            list[QPushButton]: The buttons.
        """

        browse_button = QPushButton(self.tr("Browse..."))
        apply_button = QPushButton(self.tr("Apply"))
        apply_button.setProperty("primary", True)
        delete_button = QPushButton(self.tr("Delete"))
        delete_button.setProperty("destructive", True)

        buttons: list[QPushButton] = [browse_button, apply_button, delete_button]
        for button in buttons:
            button.setProperty("transparent", transparent)
            button.setEnabled(enabled)

        return buttons
