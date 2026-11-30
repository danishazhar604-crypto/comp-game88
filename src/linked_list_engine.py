"""Real pointer-based Linked List data engine (Singly, Doubly, Circular Singly, Circular Doubly).

Every visual node and pointer in the workspace synchronizes directly with real
SinglyNode and DoublyNode objects and their actual next/prev object references.
No Python list simulation is used to represent pointer links.
"""

from __future__ import annotations

from enum import Enum
from typing import Dict, List, Optional, Tuple, Union


class LinkedListType(str, Enum):
    SINGLY = "singly"
    DOUBLY = "doubly"
    CIRCULAR_SINGLY = "circular_singly"
    CIRCULAR_DOUBLY = "circular_doubly"

    @property
    def display_name(self) -> str:
        return {
            LinkedListType.SINGLY: "Singly Linked List",
            LinkedListType.DOUBLY: "Doubly Linked List",
            LinkedListType.CIRCULAR_SINGLY: "Circular Singly Linked List",
            LinkedListType.CIRCULAR_DOUBLY: "Circular Doubly Linked List",
        }[self]


class SinglyNode:
    """Real Singly Linked List node with `data` and `next` reference."""

    def __init__(self, node_id: str, data: str) -> None:
        self.node_id: str = node_id
        self.data: str = data
        self.next: Optional[SinglyNode] = None

    def __repr__(self) -> str:
        nxt = self.next.data if self.next is not None else "NULL"
        return f"SinglyNode({self.data!r}, next->{nxt})"


class DoublyNode:
    """Real Doubly Linked List node with `prev`, `data`, and `next` references."""

    def __init__(self, node_id: str, data: str) -> None:
        self.node_id: str = node_id
        self.data: str = data
        self.prev: Optional[DoublyNode] = None
        self.next: Optional[DoublyNode] = None

    def __repr__(self) -> str:
        prv = self.prev.data if self.prev is not None else "NULL"
        nxt = self.next.data if self.next is not None else "NULL"
        return f"DoublyNode({prv}<-{self.data!r}->{nxt})"


Node = Union[SinglyNode, DoublyNode]


class LinkedListModel:
    """
    Holds the real external HEAD reference and all active nodes on the workspace.
    Pointer operations mutate actual node.next and node.prev object references.
    """

    def __init__(self, list_type: LinkedListType) -> None:
        self.list_type: LinkedListType = list_type
        self.head: Optional[Node] = None  # External HEAD reference to the first node
        self.nodes: Dict[str, Node] = {}  # Registry of placed nodes by ID
        self.null_next_marked: set[str] = set()  # Nodes explicitly linked to NULL via Next
        self.null_prev_marked: set[str] = set()  # Nodes explicitly linked to NULL via Prev
        self.slot_order: Dict[str, int] = {}     # Visual slot index for arrangement scoring

    def add_node(self, node_id: str, data: str, node_kind: str, slot_index: int = -1) -> Node:
        """Instantiate and register a real SinglyNode or DoublyNode."""
        if node_kind == "singly_node":
            node: Node = SinglyNode(node_id, data)
        elif node_kind == "doubly_node":
            node = DoublyNode(node_id, data)
        else:
            raise ValueError(f"Unsupported node_kind: {node_kind}")
        self.nodes[node_id] = node
        if slot_index >= 0:
            self.slot_order[node_id] = slot_index
        return node

    def remove_node(self, node_id: str) -> None:
        """Remove a node and cleanly unlink every incoming/outgoing pointer reference."""
        target = self.nodes.pop(node_id, None)
        self.slot_order.pop(node_id, None)
        self.null_next_marked.discard(node_id)
        self.null_prev_marked.discard(node_id)
        if target is None:
            return
        if self.head is target:
            self.head = None
        for node in self.nodes.values():
            if node.next is target:
                node.next = None
            if isinstance(node, DoublyNode) and node.prev is target:
                node.prev = None

    def set_head(self, node_id: Optional[str]) -> None:
        """Set or clear the external HEAD reference."""
        if node_id is None:
            self.head = None
        else:
            self.head = self.nodes[node_id]

    def connect_next(self, src_id: str, dst_id: Optional[str]) -> None:
        """Set src.next to dst (or None for explicit NULL)."""
        src = self.nodes[src_id]
        if dst_id is None:
            src.next = None
            self.null_next_marked.add(src_id)
        else:
            src.next = self.nodes[dst_id]
            self.null_next_marked.discard(src_id)

    def connect_prev(self, src_id: str, dst_id: Optional[str]) -> None:
        """Set src.prev to dst (or None for explicit NULL). Requires DoublyNode."""
        src = self.nodes[src_id]
        if not isinstance(src, DoublyNode):
            raise TypeError("SinglyNode does not support a prev pointer.")
        if dst_id is None:
            src.prev = None
            self.null_prev_marked.add(src_id)
        else:
            src.prev = self.nodes[dst_id]
            self.null_prev_marked.discard(src_id)

    def connect_bidirectional(self, first_id: str, second_id: str) -> None:
        """Create TWO real pointer references: first.next = second AND second.prev = first."""
        first = self.nodes[first_id]
        second = self.nodes[second_id]
        if not (isinstance(first, DoublyNode) and isinstance(second, DoublyNode)):
            raise TypeError("Bidirectional connection requires DoublyNode instances.")
        first.next = second
        second.prev = first
        self.null_next_marked.discard(first_id)
        self.null_prev_marked.discard(second_id)

    def disconnect_next(self, src_id: str) -> None:
        if src_id in self.nodes:
            self.nodes[src_id].next = None
            self.null_next_marked.discard(src_id)

    def disconnect_prev(self, src_id: str) -> None:
        node = self.nodes.get(src_id)
        if isinstance(node, DoublyNode):
            node.prev = None
            self.null_prev_marked.discard(src_id)

    def traverse_forward(self, max_steps: Optional[int] = None) -> Tuple[List[Node], bool]:
        """
        Follow real `.next` references starting from `self.head`.
        Returns (visited_nodes, returned_to_head_cycle).
        """
        if self.head is None:
            return [], False
        limit = max_steps or (len(self.nodes) + 2)
        visited: List[Node] = []
        seen_ids: set[str] = set()
        curr: Optional[Node] = self.head
        returned_to_head = False

        while curr is not None and len(visited) < limit:
            if curr.node_id in seen_ids:
                if curr is self.head:
                    returned_to_head = True
                break
            visited.append(curr)
            seen_ids.add(curr.node_id)
            curr = curr.next

        return visited, returned_to_head

    def traverse_backward(self, start_node: Optional[Node] = None, max_steps: Optional[int] = None) -> Tuple[List[Node], bool]:
        """
        Follow real `.prev` references on DoublyNodes.
        If `start_node` is omitted, starts from tail (linear) or head.prev (circular).
        Returns (visited_nodes, returned_to_start_cycle).
        """
        if self.head is None or not isinstance(self.head, DoublyNode):
            return [], False
        if start_node is None:
            fwd, is_circ = self.traverse_forward()
            if not fwd:
                return [], False
            start_node = self.head if is_circ else fwd[-1]

        limit = max_steps or (len(self.nodes) + 2)
        visited: List[Node] = []
        seen_ids: set[str] = set()
        curr: Optional[Node] = start_node
        returned_to_start = False

        while isinstance(curr, DoublyNode) and len(visited) < limit:
            if curr.node_id in seen_ids:
                if curr is start_node:
                    returned_to_start = True
                break
            visited.append(curr)
            seen_ids.add(curr.node_id)
            curr = curr.prev

        return visited, returned_to_start

    def get_tail(self) -> Optional[Node]:
        """Return the last node reached from HEAD without cycling."""
        visited, _ = self.traverse_forward()
        return visited[-1] if visited else None

    def clear(self) -> None:
        self.head = None
        self.nodes.clear()
        self.slot_order.clear()
        self.null_next_marked.clear()
        self.null_prev_marked.clear()
