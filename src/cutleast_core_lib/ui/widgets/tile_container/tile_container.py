"""
Copyright (c) Cutleast
"""

from collections.abc import Mapping
from functools import partial
from types import MappingProxyType
from typing import Optional, override
from uuid import uuid4

from cutleast_core_lib.core.utilities.typing_utils import checked_cast, not_none
from PySide6.QtCore import QByteArray, QPoint, QRect, Qt, Signal
from PySide6.QtGui import QDrag, QDragEnterEvent, QDropEvent, QResizeEvent
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget

from .drop_overlay import MIME_TYPE, DropOverlay
from .layout_splitter import LayoutSplitter
from .layout_tree import LayoutTree
from .models.group_state import GroupState
from .models.layout_state import LayoutState
from .models.placement import Placement
from .models.split_state import LayoutNode, SplitState
from .models.tile_state import TileState
from .panel_group import PanelGroup
from .tile import Tile

type _DropTarget = tuple[str, Placement, Optional[int], QRect]


class TileContainer(QWidget):
    """
    Hosts arbitrary metadata-providing QWidgets in a tabbed splitter workspace.
    """

    layoutChanged = Signal()
    """
    Signal emitted after a layout, visibility, active-tab, or splitter-ratio change.
    """

    __widgets: dict[str, QWidget]
    __parking: QWidget
    __workspace_widget: QWidget
    __workspace_vlayout: QVBoxLayout
    __empty_label: QLabel
    __overlay: DropOverlay
    __root_widget: Optional[QWidget]
    __groups: list[PanelGroup]
    __drag_identifier: Optional[str]
    __pending_drop: Optional[_DropTarget]
    __drag_token: bytes

    @override
    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)

        self.__widgets = {}
        self.__root_widget = None
        self.__groups = []
        self.__drag_identifier = None
        self.__pending_drop = None
        self.__drag_token = uuid4().hex.encode("ascii")

        self.__init_ui()

        self.__overlay.hover_changed.connect(self.__on_drag_hover)
        self.__overlay.drop_requested.connect(self.__on_drop_requested)

    def __init_ui(self) -> None:
        vlayout = QVBoxLayout()
        vlayout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(vlayout)

        self.__workspace_widget = QWidget()
        vlayout.addWidget(self.__workspace_widget, 1)

        self.__workspace_vlayout = QVBoxLayout()
        self.__workspace_vlayout.setContentsMargins(0, 0, 0, 0)
        self.__workspace_widget.setLayout(self.__workspace_vlayout)

        self.__empty_label = QLabel(self.tr("No visible panels."))
        self.__empty_label.setObjectName("empty_label")
        self.__empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.__empty_label.setWordWrap(True)
        self.__empty_label.setProperty("secondary", True)
        self.__workspace_vlayout.addWidget(self.__empty_label)

        self.__parking = QWidget(self)
        self.__parking.hide()

        self.__overlay = DropOverlay(
            self.__drag_token, self, target_at=self.__header_target_at
        )

    def addWidget(self, widget: QWidget, *, visible: bool = True) -> None:
        """
        Registers and takes ownership of a widget with the required metadata methods.

        New visible widgets become tabs in the first group. Hidden widgets remain
        accessible through external panel controls without occupying a layout slot.

        Args:
            widget (QWidget): Content implementing Tile structurally.
            visible (bool): Whether to insert the widget into the visible layout.

        Raises:
            TypeError: The widget does not supply the required metadata methods.
            ValueError: Its identifier is invalid, duplicated, or ownership would cycle.
        """

        tile: Tile = checked_cast(Tile, widget)
        identifier: str = tile.get_identifier()
        TileState(identifier=identifier)
        if identifier in self.__widgets:
            raise ValueError(f"Duplicate registered identifier '{identifier}'.")

        state: LayoutState = self.getState()
        self.__widgets[identifier] = widget
        widget.setParent(self.__parking)
        widget.hide()
        root: Optional[LayoutNode] = state.root
        if visible:
            root = LayoutTree.insert(
                root, TileState(identifier=identifier), None, Placement.Tab
            )

        self.__apply_state(LayoutState(root=root))

    def removeWidget(self, identifier: str) -> QWidget:
        """
        Unregisters a widget and transfers ownership to the caller, removing its slot.

        Args:
            identifier (str): Registered identifier.

        Raises:
            KeyError: The identifier is not registered.

        Returns:
            QWidget: Hidden widget with no parent; the caller must retain or delete it.
        """

        widget: QWidget = self.__widgets[identifier]
        state: LayoutState = self.getState()
        root: Optional[LayoutNode] = LayoutTree.remove(state.root, identifier)
        for group in self.__groups:
            group.blockSignals(True)
            group.pane().cancelAnimation()

        widget.hide()
        widget.setParent(None)
        del self.__widgets[identifier]
        self.__apply_state(LayoutState(root=root))
        return widget

    @property
    def registered_widgets(self) -> Mapping[str, QWidget]:
        """Read-only live registry for application-owned panel controls."""

        return MappingProxyType(self.__widgets)

    def isWidgetVisible(self, identifier: str) -> bool:
        """
        Reports logical visibility, including tabs that are currently inactive.

        Args:
            identifier (str): Registered identifier.

        Raises:
            KeyError: The identifier is not registered.

        Returns:
            bool: Whether the widget has a visible slot in the layout.
        """

        self.__widgets[identifier]
        return any(identifier in group.identifiers for group in self.__groups)

    def hideWidget(self, identifier: str) -> None:
        """
        Hides a widget and removes its slot, collapsing empty groups and splitters.

        Args:
            identifier (str): Registered identifier.

        Raises:
            KeyError: The identifier is not registered.
        """

        if not self.isWidgetVisible(identifier):
            return

        state: LayoutState = self.getState()
        root: Optional[LayoutNode] = LayoutTree.remove(state.root, identifier)
        self.__apply_state(LayoutState(root=root))

    def showWidget(
        self,
        identifier: str,
        *,
        relative_to: Optional[str] = None,
        placement: Placement = Placement.Tab,
    ) -> None:
        """
        Inserts a widget into the first group or beside a visible target.

        An already visible widget stays in place unless an explicit target is given.

        Args:
            identifier (str): Registered identifier to show.
            relative_to (Optional[str]): Registered target identifier.
            placement (Placement): Target-relative position; defaults to a tab.

        Raises:
            KeyError: A supplied identifier is not registered.
            ValueError:
                The target is hidden, equals the source, or placement is invalid.
        """

        self.__widgets[identifier]
        placement = Placement(placement)
        state: LayoutState = self.getState()
        root: Optional[LayoutNode] = state.root
        if relative_to is None and self.isWidgetVisible(identifier):
            return

        if relative_to is not None:
            self.__widgets[relative_to]
            if relative_to == identifier:
                raise ValueError("Source and target must be different widgets.")

        root = LayoutTree.insert(
            LayoutTree.remove(root, identifier),
            TileState(identifier=identifier),
            relative_to,
            placement,
        )

        self.__apply_state(LayoutState(root=root))

    def moveWidget(
        self,
        identifier: str,
        relative_to: str,
        placement: Placement,
        *,
        tab_index: Optional[int] = None,
    ) -> None:
        """
        Moves a widget into a tab group or into a new adjacent split.

        Args:
            identifier (str): Registered source identifier.
            relative_to (str): Registered target identifier.
            placement (Placement): Position relative to the target's whole group.
            tab_index (Optional[int]): Insertion slot in the original saved target group.

        Raises:
            KeyError: An identifier is not registered.
            ValueError:
                Source and target are equal, are hidden, or placement or the tab index is
                invalid.
        """

        self.__widgets[identifier]
        self.__widgets[relative_to]
        placement = Placement(placement)
        state: LayoutState = self.getState()
        target: Optional[GroupState] = LayoutTree.find_group(state.root, relative_to)
        if tab_index is not None and (
            target is None or not 0 <= tab_index <= len(target.tiles)
        ):
            raise ValueError("The tab insertion index is outside the target group.")

        root: LayoutNode = LayoutTree.move(
            state.root, identifier, relative_to, placement, tab_index
        )
        self.__apply_state(LayoutState(root=root))

    def getState(self) -> LayoutState:
        """
        Captures the current layout, active tabs, and intended splitter proportions.

        Returns:
            LayoutState: Immutable snapshot containing only displayed registered widgets.
        """

        return LayoutState(
            root=None
            if self.__root_widget is None
            else self.__capture_node(self.__root_widget)
        )

    def restoreState(self, state: LayoutState) -> None:
        """
        Restores a layout while keeping registered content instances alive.

        Registered widgets omitted from the state become externally accessible hidden
        widgets. Unknown identifiers and legacy hidden slots are discarded.
        Validation finishes before the current UI is changed.

        Args:
            state (LayoutState): Snapshot to restore.

        Raises:
            pydantic.ValidationError: The supplied state violates the layout schema.
        """

        validated: LayoutState = LayoutState.model_validate(state.model_dump())

        def available_group(group: GroupState) -> Optional[GroupState]:
            """
            Keeps registered, visible entries from a validated input group.

            Args:
                group (GroupState): Input group, possibly from a legacy layout.

            Returns:
                Optional[GroupState]:
                    Available group, or None when all entries disappear.
            """

            tiles: tuple[TileState, ...] = tuple(
                tile
                for tile in group.tiles
                if tile.visible and tile.identifier in self.__widgets
            )
            active: Optional[str] = group.active_identifier
            if not any(tile.identifier == active for tile in tiles):
                active = None

            return GroupState(tiles=tiles, active_identifier=active) if tiles else None

        self.__apply_state(
            LayoutState(root=LayoutTree.map_groups(validated.root, available_group))
        )

    def __capture_node(self, widget: QWidget) -> LayoutNode:
        """
        Captures the displayed widget tree without a parallel saved-layout tree.

        Args:
            widget (QWidget): Rendered group or splitter.

        Returns:
            LayoutNode: Visible node with current selection and proportions.
        """

        if isinstance(widget, PanelGroup):
            return GroupState(
                tiles=tuple(
                    TileState(identifier=identifier) for identifier in widget.identifiers
                ),
                active_identifier=widget.active_identifier,
            )

        splitter = checked_cast(LayoutSplitter, widget)
        return SplitState(
            orientation="horizontal"
            if splitter.orientation() == Qt.Orientation.Horizontal
            else "vertical",
            children=(
                self.__capture_node(not_none(splitter.widget(0))),
                self.__capture_node(not_none(splitter.widget(1))),
            ),
            ratio=splitter.ratio,
        )

    def __apply_state(self, state: LayoutState) -> None:
        """
        Rebuilds presentation containers while preserving the content widget instances.

        Args:
            state (LayoutState): New validated state.
        """

        if self.__drag_identifier is not None:
            # Retired groups block signals; finish routing before replacing them.
            QDrag.cancel()
            self.__on_drag_finished(self.__drag_identifier, Qt.DropAction.IgnoreAction)

        self.setUpdatesEnabled(False)
        try:
            # Reparenting emits intermediate tab changes that are not valid snapshots.
            for group in self.__groups:
                group.blockSignals(True)
                group.pane().cancelAnimation()

            for widget in self.__widgets.values():
                widget.hide()
                widget.setParent(self.__parking)

            if self.__root_widget is not None:
                self.__workspace_vlayout.removeWidget(self.__root_widget)
                self.__root_widget.hide()
                self.__root_widget.deleteLater()

            self.__groups.clear()
            self.__root_widget = (
                None if state.root is None else self.__build_node(state.root)
            )
            self.__empty_label.setVisible(self.__root_widget is None)
            if self.__root_widget is not None:
                self.__workspace_vlayout.addWidget(self.__root_widget)
                self.__root_widget.show()
        finally:
            self.setUpdatesEnabled(True)

        self.layoutChanged.emit()

    def __build_node(self, node: LayoutNode) -> QWidget:
        """
        Builds the visible layout from registered groups and binary splitters.

        Args:
            node (LayoutNode): Node containing only registered, visible widgets.

        Returns:
            QWidget: Rendered group or splitter.
        """

        if isinstance(node, GroupState):
            widgets: list[tuple[str, QWidget]] = [
                (tile.identifier, self.__widgets[tile.identifier]) for tile in node.tiles
            ]
            group = PanelGroup(widgets, node.active_identifier, self.__workspace_widget)
            group.drag_started.connect(self.__on_drag_started)
            group.drag_finished.connect(self.__on_drag_finished)
            group.drag_entered.connect(self.__on_tab_drag_entered)
            group.tab_drop_requested.connect(
                partial(self.__on_tab_drop_requested, group)
            )
            group.tabBar().tabMoved.connect(self.layoutChanged)
            group.hide_requested.connect(self.hideWidget)
            group.currentChanged.connect(self.__on_current_tab_changed)
            self.__groups.append(group)
            return group

        orientation: Qt.Orientation = (
            Qt.Orientation.Horizontal
            if node.orientation == "horizontal"
            else Qt.Orientation.Vertical
        )
        splitter = LayoutSplitter(orientation, node.ratio, self.__workspace_widget)
        splitter.addWidget(self.__build_node(node.children[0]))
        splitter.addWidget(self.__build_node(node.children[1]))
        splitter.splitterMoved.connect(self.layoutChanged)
        return splitter

    def __on_current_tab_changed(self, index: int) -> None:
        """
        Announces selection changes without rebuilding the widget tree.

        Args:
            index (int): New active index supplied by Qt.
        """

        if index >= 0:
            self.layoutChanged.emit()

    @override
    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        self.__overlay.setGeometry(self.rect())

    def __on_drag_started(self, identifier: str, drag: QDrag) -> None:
        """
        Authenticates a bar-owned drag and enables layout-specific drop routing.

        Args:
            identifier (str): Registered source widget.
            drag (QDrag):
                Prepared native drag; the source owns its execution and cleanup.
        """

        self.__drag_identifier = identifier
        self.__pending_drop = None
        # Keep the bar's generic tab MIME marker alongside workspace authentication.
        drag.mimeData().setData(MIME_TYPE, QByteArray(self.__drag_token))
        self.__overlay.setGeometry(self.rect())
        self.__overlay.reset()
        self.__overlay.setDragSource(not_none(drag.source()))
        self.__overlay.show()
        self.__overlay.raise_()

    def __on_drag_finished(self, identifier: str, result: Qt.DropAction) -> None:
        """
        Clears destination feedback and commits only after the source has restored
        itself.

        Args:
            identifier (str): Registered source widget.
            result (Qt.DropAction): Native drag result after the source's own cleanup.
        """

        if identifier != self.__drag_identifier:
            return

        self.__overlay.hide()
        self.__overlay.reset()
        self.__drag_identifier = None
        target: Optional[_DropTarget] = self.__pending_drop
        self.__pending_drop = None
        if result == Qt.DropAction.MoveAction and target is not None:
            self.moveWidget(identifier, target[0], target[1], tab_index=target[2])

    def __on_tab_drag_entered(self, event: QDragEnterEvent) -> None:
        """
        Authenticates an incoming header transfer without controlling its preview.

        Args:
            event (QDragEnterEvent): Event forwarded by the destination group.
        """

        if self.__overlay.acceptsDrag(event):
            event.setDropAction(Qt.DropAction.MoveAction)
            event.accept()
        else:
            event.ignore()

    def __on_tab_drop_requested(
        self, group: PanelGroup, index: int, event: QDropEvent
    ) -> None:
        """
        Retains an incoming transfer for mutation after the source drag completes.

        Args:
            group (PanelGroup): Destination group.
            index (int): Native destination insertion boundary.
            event (QDropEvent): Drop to accept after workspace authentication.
        """

        if not self.__overlay.acceptsDrag(event):
            event.ignore()
            return

        self.__pending_drop = (
            group.active_identifier,
            Placement.Tab,
            index,
            QRect(group.mapTo(self, QPoint()), group.size()),
        )
        event.setDropAction(Qt.DropAction.MoveAction)
        event.accept()

    def __header_target_at(self, position: QPoint) -> Optional[QWidget]:
        """
        Finds a native event target across the complete panel-header width.

        Args:
            position (QPoint): Pointer relative to the container's drop surface.

        Returns:
            Optional[QWidget]: Destination tab bar, or None over content/outside panels.
        """

        global_position: QPoint = self.mapToGlobal(position)
        return next(
            (
                group.tabBar()
                for group in self.__groups
                if group.contains_tab_drop_position(global_position)
            ),
            None,
        )

    def __on_drag_hover(self, position: QPoint) -> None:
        """
        Highlights the inferred target group and insertion operation.

        Args:
            position (QPoint): Pointer in workspace coordinates.
        """

        target: Optional[_DropTarget] = self.__find_drop_target(position)
        if target is None:
            self.__overlay.setPreview(None)
            return

        placement: Placement = target[1]
        rectangle: QRect = target[3]
        labels: dict[Placement, str] = {
            Placement.Left: self.tr("Split left"),
            Placement.Right: self.tr("Split right"),
            Placement.Top: self.tr("Split above"),
            Placement.Bottom: self.tr("Split below"),
            Placement.Tab: self.tr("Insert tab"),
        }
        self.__overlay.setPreview(rectangle, labels[placement])

    def __on_drop_requested(self, position: QPoint) -> None:
        """
        Defers mutation so a drag cannot destroy the tab bar that initiated it.

        Args:
            position (QPoint): Final pointer position in workspace coordinates.
        """

        self.__pending_drop = self.__find_drop_target(position)

    def __find_drop_target(self, position: QPoint) -> Optional[_DropTarget]:
        """
        Resolves edge splits, central tab drops, and tab-bar insertion positions.

        Args:
            position (QPoint): Pointer position relative to this container.

        Returns:
            Optional[_DropTarget]: Anchor, placement, saved tab index, and preview area.
        """

        if self.__drag_identifier is None:
            return None

        for group in self.__groups:
            rectangle = QRect(group.mapTo(self, QPoint()), group.size())
            if not rectangle.contains(position):
                continue

            anchor: Optional[str] = next(
                (
                    identifier
                    for identifier in group.identifiers
                    if identifier != self.__drag_identifier
                ),
                None,
            )
            if anchor is None:
                return None

            global_position: QPoint = self.mapToGlobal(position)
            if group.contains_tab_drop_position(global_position):
                return None

            placement: Placement = TileContainer.__edge_placement(rectangle, position)
            preview: QRect = TileContainer.__preview_rectangle(rectangle, placement)
            return anchor, placement, None, preview

        return None

    @staticmethod
    def __edge_placement(rectangle: QRect, position: QPoint) -> Placement:
        """
        Chooses the closest edge inside the outer quarter of a panel.

        Args:
            rectangle (QRect): Panel rectangle.
            position (QPoint): Pointer position in the same coordinate system.

        Returns:
            Placement: Closest edge, or a tab insertion for the center.
        """

        horizontal: float = (position.x() - rectangle.left()) / max(1, rectangle.width())
        vertical: float = (position.y() - rectangle.top()) / max(1, rectangle.height())
        distances: dict[Placement, float] = {
            Placement.Left: horizontal,
            Placement.Right: 1 - horizontal,
            Placement.Top: vertical,
            Placement.Bottom: 1 - vertical,
        }
        edge: Placement = min(distances, key=lambda key: distances[key])
        return edge if distances[edge] < 0.25 else Placement.Tab

    @staticmethod
    def __preview_rectangle(rectangle: QRect, placement: Placement) -> QRect:
        """
        Builds the approximate half-panel region occupied by a drop.

        Args:
            rectangle (QRect): Target panel geometry.
            placement (Placement): Requested insertion operation.

        Returns:
            QRect: Preview geometry in container coordinates.
        """

        preview = QRect(rectangle)
        if placement == Placement.Left:
            preview.setRight(rectangle.center().x())
        elif placement == Placement.Right:
            preview.setLeft(rectangle.center().x())
        elif placement == Placement.Top:
            preview.setBottom(rectangle.center().y())
        elif placement == Placement.Bottom:
            preview.setTop(rectangle.center().y())

        return preview
