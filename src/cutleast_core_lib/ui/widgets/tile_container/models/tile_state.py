"""
Copyright (c) Cutleast
"""

from pydantic import BaseModel, Field


class TileState(BaseModel, frozen=True, extra="forbid"):
    """
    Stores a visible content widget's identity within a tab group.
    """

    identifier: str = Field(min_length=1, pattern=r"\S")
    """Stable identifier supplied by the content widget."""

    visible: bool = Field(default=True, exclude_if=bool)
    """Legacy input flag; false entries are discarded when restoring a layout."""
