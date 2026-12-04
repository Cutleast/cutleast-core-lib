"""
Copyright (c) Cutleast
"""

from collections.abc import Callable
from typing import Literal, Optional

from cutleast_core_lib.core.utilities.typing_utils import not_none

from .models.group_state import GroupState
from .models.placement import Placement
from .models.split_state import LayoutNode, SplitState
from .models.tile_state import TileState


class LayoutTree:
    """
    Performs immutable layout edits independently of live Qt widgets.
    """

    @staticmethod
    def find_group(root: Optional[LayoutNode], identifier: str) -> Optional[GroupState]:
        """
        Finds the visible group containing an identifier.

        Args:
            root (Optional[LayoutNode]): Tree to search.
            identifier (str): Widget identifier.

        Returns:
            Optional[GroupState]: Containing group, if present.
        """

        if root is None:
            return None

        if isinstance(root, GroupState):
            return (
                root
                if any(tile.identifier == identifier for tile in root.tiles)
                else None
            )

        return LayoutTree.find_group(
            root.children[0], identifier
        ) or LayoutTree.find_group(root.children[1], identifier)

    @staticmethod
    def map_groups(
        root: Optional[LayoutNode],
        transform: Callable[[GroupState], Optional[LayoutNode]],
    ) -> Optional[LayoutNode]:
        """
        Transforms groups and collapses splitters whose children were removed.

        Args:
            root (Optional[LayoutNode]): Input tree.
            transform (Callable[[GroupState], Optional[LayoutNode]]): Group replacement.

        Returns:
            Optional[LayoutNode]: Updated tree with no empty splitters.
        """

        if root is None:
            return None

        if isinstance(root, GroupState):
            return transform(root)

        first: Optional[LayoutNode] = LayoutTree.map_groups(root.children[0], transform)
        second: Optional[LayoutNode] = LayoutTree.map_groups(root.children[1], transform)
        if first is None:
            return second

        if second is None:
            return first

        return SplitState(
            orientation=root.orientation, children=(first, second), ratio=root.ratio
        )

    @staticmethod
    def remove(root: Optional[LayoutNode], identifier: str) -> Optional[LayoutNode]:
        """
        Removes a widget slot and collapses groups that become empty.

        Args:
            root (Optional[LayoutNode]): Input tree.
            identifier (str): Identifier to remove.

        Returns:
            Optional[LayoutNode]: Updated tree.
        """

        group: Optional[GroupState] = LayoutTree.find_group(root, identifier)
        if group is None:
            return root

        tiles: tuple[TileState, ...] = tuple(
            tile for tile in group.tiles if tile.identifier != identifier
        )
        active: Optional[str] = group.active_identifier
        if active == identifier:
            active = tiles[0].identifier if tiles else None

        replacement: Optional[GroupState] = (
            GroupState(tiles=tiles, active_identifier=active) if tiles else None
        )
        return LayoutTree.map_groups(
            root, lambda candidate: replacement if candidate is group else candidate
        )

    @staticmethod
    def insert(
        root: Optional[LayoutNode],
        tile: TileState,
        relative_to: Optional[str],
        placement: Placement,
        tab_index: Optional[int] = None,
    ) -> LayoutNode:
        """
        Inserts a tile as a tab or into a new half-sized adjacent group.

        Args:
            root (Optional[LayoutNode]): Input tree without the inserted tile.
            tile (TileState): Tile to insert.
            relative_to (Optional[str]): Target; None selects the first saved group.
            placement (Placement): Desired position relative to the target group.
            tab_index (Optional[int]): Saved slot insertion index; None appends a tab.

        Raises:
            ValueError: The requested target does not exist.

        Returns:
            LayoutNode: Updated tree.
        """

        new_group = GroupState(tiles=(tile,), active_identifier=tile.identifier)
        if root is None:
            if relative_to is not None:
                raise ValueError(f"Unknown target '{relative_to}'.")

            return new_group

        target: str = relative_to or LayoutTree.__first_identifier(root)
        group: GroupState = not_none(LayoutTree.find_group(root, target))

        replacement: LayoutNode
        if placement == Placement.Tab:
            tiles: list[TileState] = list(group.tiles)
            tiles.insert(len(tiles) if tab_index is None else tab_index, tile)
            replacement = GroupState(
                tiles=tuple(tiles), active_identifier=tile.identifier
            )
        else:
            orientation: Literal["horizontal", "vertical"] = (
                "horizontal"
                if placement in (Placement.Left, Placement.Right)
                else "vertical"
            )
            children: tuple[LayoutNode, LayoutNode] = (
                (new_group, group)
                if placement in (Placement.Left, Placement.Top)
                else (group, new_group)
            )
            replacement = SplitState(orientation=orientation, children=children)

        return not_none(
            LayoutTree.map_groups(
                root, lambda candidate: replacement if candidate is group else candidate
            )
        )

    @staticmethod
    def move(
        root: Optional[LayoutNode],
        identifier: str,
        relative_to: str,
        placement: Placement,
        tab_index: Optional[int] = None,
    ) -> LayoutNode:
        """
        Moves a widget, preserving the slots of all other widgets.

        Args:
            root (Optional[LayoutNode]): Input tree.
            identifier (str): Source identifier.
            relative_to (str): Target identifier, distinct from the source.
            placement (Placement): Desired position relative to the target group.
            tab_index (Optional[int]): Insertion index in the original target group.

        Raises:
            ValueError: Source and target are equal, or either is missing.

        Returns:
            LayoutNode: Updated layout with the moved widget visible and active.
        """

        if identifier == relative_to:
            raise ValueError("Source and target must be different widgets.")

        source: GroupState = not_none(LayoutTree.find_group(root, identifier))
        target: GroupState = not_none(LayoutTree.find_group(root, relative_to))

        if source is target and tab_index is not None:
            source_index: int = next(
                index
                for index, tile in enumerate(source.tiles)
                if tile.identifier == identifier
            )
            if source_index < tab_index:
                tab_index -= 1

        remaining: Optional[LayoutNode] = LayoutTree.remove(root, identifier)
        return LayoutTree.insert(
            remaining,
            TileState(identifier=identifier),
            relative_to,
            placement,
            tab_index,
        )

    @staticmethod
    def __first_identifier(root: LayoutNode) -> str:
        """
        Selects the first saved tile in depth-first order.

        Args:
            root (LayoutNode): Nonempty tree.

        Returns:
            str: First visible identifier.
        """

        if isinstance(root, GroupState):
            return root.tiles[0].identifier

        return LayoutTree.__first_identifier(root.children[0])
