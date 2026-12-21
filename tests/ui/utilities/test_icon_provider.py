"""
Copyright (c) Cutleast
"""

from PySide6.QtCore import QSize
from PySide6.QtGui import QColor, QIcon, QImage

from cutleast_core_lib.test.base_test import BaseTest
from cutleast_core_lib.ui.theme.manager import ThemeManager
from cutleast_core_lib.ui.utilities.icon_provider import IconProvider


class TestIconProvider(BaseTest):
    """
    Tests `ui.utilities.icon_provider.IconProvider`.
    """

    @staticmethod
    def __opaque_color(icon: QIcon, mode: QIcon.Mode, state: QIcon.State) -> QColor:
        """
        Returns the color of the first opaque pixel of an icon.
        """

        image: QImage = icon.pixmap(QSize(32, 32), mode, state).toImage()
        for y in range(image.height()):
            for x in range(image.width()):
                color = image.pixelColor(x, y)
                if color.alpha() == 255:
                    return color

        raise AssertionError("Icon has no opaque pixel")

    def test_qta_icon_keeps_on_color_when_hovered(
        self, _theme_manager: ThemeManager
    ) -> None:
        """
        Test that a checked qtawesome icon keeps its on color under the mouse instead
        of the active color.
        """

        # given
        icon: QIcon = IconProvider.get_qta_icon(
            "mdi6.square",
            color_active=IconProvider.Color.Text,
            color_on=IconProvider.Color.Primary,
        )
        theme = _theme_manager.theme

        # when
        hovered_on: QColor = self.__opaque_color(icon, QIcon.Mode.Active, QIcon.State.On)
        hovered_off: QColor = self.__opaque_color(
            icon, QIcon.Mode.Active, QIcon.State.Off
        )

        # then
        assert hovered_on == QColor(theme.resolve(IconProvider.Color.Primary))
        assert hovered_off == QColor(theme.resolve(IconProvider.Color.Text))
