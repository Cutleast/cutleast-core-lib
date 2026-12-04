"""
Copyright (c) Cutleast
"""

from __future__ import annotations

from typing import Annotated, Literal

from cutleast_core_lib.core.utilities.pydantic_utils import include_literal_defaults
from pydantic import BaseModel, Field

from .group_state import GroupState


@include_literal_defaults
class SplitState(BaseModel, frozen=True, extra="forbid"):
    """
    Stores a binary splitter with a proportional first-child size.
    """

    kind: Literal["split"] = "split"
    """Discriminator retained by the core serializer for recursive JSON validation."""

    orientation: Literal["horizontal", "vertical"]
    """Horizontal places children side by side; vertical stacks them."""

    children: tuple[LayoutNode, LayoutNode]
    """Exactly two child groups or nested splitters."""

    ratio: float = Field(default=0.5, gt=0, lt=1, allow_inf_nan=False)
    """First child's share of the available space, excluding the splitter handle."""


type LayoutNode = Annotated[GroupState | SplitState, Field(discriminator="kind")]
"""A discriminated tab-group or splitter node."""

SplitState.model_rebuild()
