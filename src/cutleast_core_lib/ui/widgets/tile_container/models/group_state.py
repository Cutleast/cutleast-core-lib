"""
Copyright (c) Cutleast
"""

from typing import Literal, Optional, Self

from cutleast_core_lib.core.utilities.pydantic_utils import include_literal_defaults
from pydantic import BaseModel, Field, model_validator

from .tile_state import TileState


@include_literal_defaults
class GroupState(BaseModel, frozen=True, extra="forbid"):
    """
    Stores an ordered group of visible tabs.
    """

    kind: Literal["group"] = "group"
    """Discriminator retained by the core serializer when defaults are excluded."""

    tiles: tuple[TileState, ...] = Field(min_length=1)
    """Ordered visible widgets; legacy inputs are filtered during restoration."""

    active_identifier: Optional[str] = None
    """Selected tab; None selects the first tab when restoring."""

    @model_validator(mode="after")
    def validate_active_identifier(self) -> Self:
        """
        Ensures the preferred active tab belongs to this group.

        Returns:
            Self: Validated group.

        Raises:
            ValueError: The active identifier is not a member of the group.
        """

        if self.active_identifier is not None and not any(
            tile.identifier == self.active_identifier for tile in self.tiles
        ):
            raise ValueError("The active identifier must belong to its group.")

        return self
