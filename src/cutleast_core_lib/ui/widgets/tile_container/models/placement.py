"""
Copyright (c) Cutleast
"""

from enum import StrEnum


class Placement(StrEnum):
    """
    Position of a widget relative to a target tab group.
    """

    Left = "left"
    """Split to the left of the target."""

    Right = "right"
    """Split to the right of the target."""

    Top = "top"
    """Split above the target."""

    Bottom = "bottom"
    """Split below the target."""

    Tab = "tab"
    """Insert as a tab in the target group."""
