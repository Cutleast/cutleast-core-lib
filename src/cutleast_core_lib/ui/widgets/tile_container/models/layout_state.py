"""
Copyright (c) Cutleast
"""

from typing import Literal, Optional, Self

from cutleast_core_lib.core.utilities.pydantic_utils import include_literal_defaults
from pydantic import BaseModel, model_validator

from .group_state import GroupState
from .split_state import LayoutNode


@include_literal_defaults
class LayoutState(BaseModel, frozen=True, extra="forbid"):
    """
    Stores the visible layout without serializing live QWidget instances.
    """

    version: Literal[1] = 1
    """Persistence schema version; unsupported versions are rejected."""

    root: Optional[LayoutNode] = None
    """Visible layout tree, or None when every panel is hidden."""

    @model_validator(mode="after")
    def validate_unique_identifiers(self) -> Self:
        """
        Rejects duplicated widget identifiers anywhere in the tree.

        Returns:
            Self: Validated layout.

        Raises:
            ValueError: A widget identifier occurs more than once.
        """

        pending: list[LayoutNode] = [] if self.root is None else [self.root]
        identifiers: set[str] = set()
        while pending:
            node: LayoutNode = pending.pop()
            if isinstance(node, GroupState):
                for tile in node.tiles:
                    if tile.identifier in identifiers:
                        raise ValueError(f"Duplicate identifier '{tile.identifier}'.")
                    identifiers.add(tile.identifier)
            else:
                pending.extend(node.children)

        return self
