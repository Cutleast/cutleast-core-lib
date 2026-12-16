"""
Copyright (c) Cutleast
"""

from typing import override

from cutleast_core_lib.ui.widgets.hex_view import HexView

from .demo import Demo


class HexViewDemo(Demo):
    """
    Shows the hex dump.
    """

    @override
    @classmethod
    def get_title(cls) -> str:
        return "HexView"

    @override
    def _init_sections(self) -> None:
        view = HexView(bytes_per_line=16)
        view.setFixedHeight(180)
        view.setData(bytes(range(256)), base_offset=0x1000)
        view.setHighlight(0x40, 8)
        self._add_section("HexView", view)
