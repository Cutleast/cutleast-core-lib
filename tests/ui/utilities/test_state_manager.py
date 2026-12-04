"""
Copyright (c) Cutleast
"""

from pathlib import Path

from PySide6.QtWidgets import QApplication

from cutleast_core_lib.test.utils import Utils
from cutleast_core_lib.ui.utilities.state_manager import WidgetStateManager


class TestWidgetStateManager:
    """
    Tests `cutleast_core_lib.ui.utilities.state_manager.WidgetStateManager`.
    """

    def test_save_creates_missing_data_folder(
        self, qapp: QApplication, tmp_path: Path
    ) -> None:
        """
        Tests that saving creates the data folder when it does not exist yet.
        """

        # given
        data_path: Path = tmp_path / "data"
        manager = WidgetStateManager(data_path)

        # when
        try:
            manager.save()
        finally:
            Utils.reset_singleton(WidgetStateManager)

        # then
        assert (data_path / "ui_states.json").is_file()
