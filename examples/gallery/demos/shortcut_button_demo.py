"""
Copyright (c) Cutleast
"""

from typing import override

from cutleast_core_lib.ui.utilities.icon_provider import IconProvider
from cutleast_core_lib.ui.widgets.shortcut_button import ShortcutButton

from .demo import Demo


class ShortcutButtonDemo(Demo):
    """
    Shows buttons with a shortcut.
    """

    @override
    @classmethod
    def get_title(cls) -> str:
        return "ShortcutButton"

    @override
    def _init_sections(self) -> None:
        button = ShortcutButton(self.tr("Search"), "Ctrl+K")
        icon_button = ShortcutButton(self.tr("Open Folder..."), "Ctrl+O")
        IconProvider.bind_qta_icon(icon_button, icon_button.setIcon, "mdi6.folder-open")
        transparent_button = ShortcutButton(self.tr("Transparent"), "0:14")
        transparent_button.setProperty("transparent", True)
        disabled_button = ShortcutButton(self.tr("Disabled"), "Ctrl+D")
        disabled_button.setEnabled(False)
        self._add_section(
            "ShortcutButton", button, icon_button, transparent_button, disabled_button
        )
