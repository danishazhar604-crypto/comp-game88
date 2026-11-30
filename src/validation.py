"""Intelligent component compatibility validation and full Linked List structural checking.

Distinguishes strictly between:
1. Type Errors (rejected immediately on drag-and-drop with contextual feedback and return animation)
2. Connection Errors (checked logically when the student presses Check Path)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from .linked_list_engine import DoublyNode, LinkedListModel, LinkedListType, SinglyNode


# Component kinds available in the Toolbox
SINGLY_NODE = "singly_node"
DOUBLY_NODE = "doubly_node"
ARROW_FORWARD = "arrow_forward"
ARROW_BACKWARD = "arrow_backward"
ARROW_BIDIRECTIONAL = "arrow_bidirectional"
ARROW_CIRCULAR = "arrow_circular"
MARKER_HEAD = "marker_head"
MARKER_NULL = "marker_null"
MARKER_RETURN_START = "marker_return_start"


@dataclass
class DropValidationResult:
    allowed: bool
    badge: str = ""
    message: str = ""


@dataclass
class PathValidationResult:
    is_valid: bool
    summary: str
    errors: List[str] = field(default_factory=list)
    correct_connections: int = 0
    incorrect_connections: int = 0
    # Granular flags for the 100-point scoring rubric
    node_type_ok: bool = False
    arrangement_ok: bool = False
    pointer_directions_ok: bool = False
    head_connection_ok: bool = False
    end_or_circular_ok: bool = False
    forward_ratio: float = 0.0
    backward_ratio: float = 0.0
    traversal_order: List[str] = field(default_factory=list)


def validate_component_drop(list_type: LinkedListType, component_kind: str) -> DropValidationResult:
    """
    Validate component compatibility IMMEDIATELY when dragged onto the workspace.
    Rejects incompatible node types, pointer types, or NULL/circular markers.
    """
    if list_type == LinkedListType.SINGLY:
        if component_kind in (SINGLY_NODE, ARROW_FORWARD, MARKER_HEAD, MARKER_NULL):
            return DropValidationResult(True)
        return DropValidationResult(
            allowed=False,
            badge="Incorrect Component",
            message="This is a Singly Linked List. Use Data + Next nodes and forward pointers only.",
        )

    if list_type == LinkedListType.DOUBLY:
        if component_kind in (DOUBLY_NODE, ARROW_FORWARD, ARROW_BACKWARD, ARROW_BIDIRECTIONAL, MARKER_HEAD, MARKER_NULL):
            return DropValidationResult(True)
        if component_kind == SINGLY_NODE:
            return DropValidationResult(
                allowed=False,
                badge="Incorrect Component",
                message="This structure requires a Doubly Node containing Prev, Data and Next.",
            )
        return DropValidationResult(
            allowed=False,
            badge="Incorrect Component",
            message="A linear Doubly Linked List terminates at NULL — do not use circular return connectors.",
        )

    if list_type == LinkedListType.CIRCULAR_SINGLY:
        if component_kind in (SINGLY_NODE, ARROW_FORWARD, ARROW_CIRCULAR, MARKER_HEAD, MARKER_RETURN_START):
            return DropValidationResult(True)
        if component_kind == MARKER_NULL:
            return DropValidationResult(
                allowed=False,
                badge="Incorrect Component",
                message="A Circular Linked List does not terminate at NULL. Connect the final node back to HEAD.",
            )
        if component_kind == DOUBLY_NODE:
            return DropValidationResult(
                allowed=False,
                badge="Incorrect Component",
                message="Circular Singly Linked Lists use Data + Next nodes with one-way forward links.",
            )
        return DropValidationResult(
            allowed=False,
            badge="Incorrect Component",
            message="Circular Singly Linked Lists move forward only — backward and bidirectional arrows are not allowed.",
        )

    if list_type == LinkedListType.CIRCULAR_DOUBLY:
        if component_kind in (
            DOUBLY_NODE,
            ARROW_FORWARD,
            ARROW_BACKWARD,
            ARROW_BIDIRECTIONAL,
            ARROW_CIRCULAR,
            MARKER_HEAD,
            MARKER_RETURN_START,
        ):
            return DropValidationResult(True)
        if component_kind == MARKER_NULL:
            return DropValidationResult(
                allowed=False,
                badge="Incorrect Component",
                message="A Circular Doubly Linked List has no NULL endpoint. Link the last and first nodes together.",
            )
        if component_kind == SINGLY_NODE:
            return DropValidationResult(
                allowed=False,
                badge="Incorrect Component",
                message="This structure requires a Doubly Node containing Prev, Data and Next.",
            )
        return DropValidationResult(
            allowed=False,
            badge="Incorrect Component",
            message="Both Prev and Next connections are required for this structure.",
        )

    return DropValidationResult(False, "Incorrect Component", "Unsupported Linked List type.")


def validate_structure(model: LinkedListModel, expected_values: List[str]) -> PathValidationResult:
    """
    Inspect the real node references (`head`, `.next`, `.prev`) inside `model`
    against the required sequence `expected_values` and `model.list_type`.
    """
    lt = model.list_type
    n_expected = len(expected_values)
    errors: List[str] = []
    correct_conns = 0
    incorrect_conns = 0

    # 1. Node type check
    expected_cls = SinglyNode if lt in (LinkedListType.SINGLY, LinkedListType.CIRCULAR_SINGLY) else DoublyNode
    placed_nodes = list(model.nodes.values())
    node_type_ok = len(placed_nodes) == n_expected and all(isinstance(n, expected_cls) for n in placed_nodes)
    if len(placed_nodes) < n_expected:
        errors.append(f"Place all {n_expected} required nodes ({', '.join(expected_values)}). Currently placed: {len(placed_nodes)}.")
    elif len(placed_nodes) > n_expected:
        errors.append(f"Too many nodes placed ({len(placed_nodes)}). Keep exactly {n_expected} nodes.")
    if placed_nodes and not all(isinstance(n, expected_cls) for n in placed_nodes):
        errors.append(f"All nodes must be {expected_cls.__name__} blocks for a {lt.display_name}.")

    # 2. HEAD connection check
    head_ok = model.head is not None and model.head.data == expected_values[0]
    if model.head is None:
        errors.append(f"HEAD is not connected. Point HEAD to the first node ({expected_values[0]}).")
        incorrect_conns += 1
    elif model.head.data != expected_values[0]:
        errors.append(f"HEAD currently points to '{model.head.data}', expected '{expected_values[0]}'.")
        incorrect_conns += 1
    else:
        correct_conns += 1

    # 3. Traverse forward via real `.next` references
    fwd_nodes, fwd_cycle_to_head = model.traverse_forward()
    traversal_order = [n.data for n in fwd_nodes]

    # Arrangement check (either by visual slots or forward sequence)
    if len(placed_nodes) == n_expected:
        by_slot = sorted(placed_nodes, key=lambda nd: model.slot_order.get(nd.node_id, 999))
        slot_vals = [n.data for n in by_slot]
        arrangement_ok = (slot_vals == expected_values) or (traversal_order == expected_values)
    else:
        arrangement_ok = False
    if not arrangement_ok and len(placed_nodes) == n_expected:
        errors.append(f"Arrange the nodes in the required order: {' → '.join(expected_values)}.")

    # 4. Forward pointer check
    expected_fwd_links = max(0, n_expected - 1)
    good_fwd = 0
    for i in range(len(fwd_nodes) - 1):
        if i + 1 < n_expected and fwd_nodes[i].data == expected_values[i] and fwd_nodes[i + 1].data == expected_values[i + 1]:
            good_fwd += 1
            correct_conns += 1
        else:
            incorrect_conns += 1
    fwd_missing = expected_fwd_links - good_fwd
    if fwd_missing > 0:
        errors.append(f"Missing or misaligned forward (Next) pointer(s): {good_fwd}/{expected_fwd_links} correct.")

    forward_ratio = (good_fwd / expected_fwd_links) if expected_fwd_links > 0 else 1.0

    # 5. Backward pointer check (for Doubly variants)
    backward_ratio = 1.0
    if lt in (LinkedListType.DOUBLY, LinkedListType.CIRCULAR_DOUBLY):
        good_bwd = 0
        for i in range(1, len(fwd_nodes)):
            cur = fwd_nodes[i]
            prev_expected = fwd_nodes[i - 1]
            if isinstance(cur, DoublyNode) and cur.prev is prev_expected:
                good_bwd += 1
                correct_conns += 1
            else:
                incorrect_conns += 1
        backward_ratio = (good_bwd / expected_fwd_links) if expected_fwd_links > 0 else 1.0
        if good_bwd < expected_fwd_links:
            errors.append(
                f"Both Prev and Next connections are required: {good_bwd}/{expected_fwd_links} backward (Prev) links connected."
            )

    pointer_directions_ok = (forward_ratio == 1.0) and (backward_ratio == 1.0) and (len(fwd_nodes) == n_expected)

    # 6. NULL / Circular termination check
    end_or_circular_ok = False
    tail = fwd_nodes[-1] if fwd_nodes else None
    head = model.head

    if lt == LinkedListType.SINGLY:
        if tail is not None and len(fwd_nodes) == n_expected and tail.next is None:
            if tail.node_id in model.null_next_marked:
                end_or_circular_ok = True
                correct_conns += 1
            else:
                errors.append(f"Connect the last node ({tail.data}) Next pointer to NULL.")
                incorrect_conns += 1
        elif fwd_cycle_to_head:
            errors.append("Singly Linked List must end at NULL, not loop back to HEAD.")
            incorrect_conns += 1
        else:
            errors.append("Complete the chain and terminate the last node's Next pointer at NULL.")
            incorrect_conns += 1

    elif lt == LinkedListType.DOUBLY:
        first_prev_ok = isinstance(head, DoublyNode) and head.prev is None and head.node_id in model.null_prev_marked
        last_next_ok = isinstance(tail, DoublyNode) and len(fwd_nodes) == n_expected and tail.next is None and tail.node_id in model.null_next_marked
        if first_prev_ok:
            correct_conns += 1
        else:
            errors.append(f"Connect the first node ({expected_values[0]}) Prev pointer to NULL.")
            incorrect_conns += 1
        if last_next_ok:
            correct_conns += 1
        else:
            errors.append(f"Connect the last node ({expected_values[-1]}) Next pointer to NULL.")
            incorrect_conns += 1
        if fwd_cycle_to_head:
            errors.append("Linear Doubly Linked List must not form a circular loop.")
            incorrect_conns += 1
        end_or_circular_ok = first_prev_ok and last_next_ok and not fwd_cycle_to_head

    elif lt == LinkedListType.CIRCULAR_SINGLY:
        if tail is not None and len(fwd_nodes) == n_expected and tail.next is head and fwd_cycle_to_head:
            end_or_circular_ok = True
            correct_conns += 1
        else:
            errors.append(f"Connect the last node ({expected_values[-1]}) Next pointer back to HEAD ({expected_values[0]}) using the circular connector.")
            incorrect_conns += 1

    elif lt == LinkedListType.CIRCULAR_DOUBLY:
        last_to_first = (
            isinstance(tail, DoublyNode)
            and head is not None
            and len(fwd_nodes) == n_expected
            and tail.next is head
            and fwd_cycle_to_head
        )
        first_to_last = (
            isinstance(head, DoublyNode)
            and tail is not None
            and len(fwd_nodes) == n_expected
            and head.prev is tail
        )
        if last_to_first:
            correct_conns += 1
        else:
            errors.append(f"Connect the last node ({expected_values[-1]}) Next pointer back to the first node ({expected_values[0]}).")
            incorrect_conns += 1
        if first_to_last:
            correct_conns += 1
        else:
            errors.append(f"Connect the first node ({expected_values[0]}) Prev pointer back to the last node ({expected_values[-1]}).")
            incorrect_conns += 1
        end_or_circular_ok = last_to_first and first_to_last

    is_valid = (
        node_type_ok
        and arrangement_ok
        and pointer_directions_ok
        and head_ok
        and end_or_circular_ok
        and not errors
    )

    summary = (
        f"Path Verified! Valid {lt.display_name} constructed."
        if is_valid
        else "Path incomplete or contains connection errors. Review the highlights below."
    )

    return PathValidationResult(
        is_valid=is_valid,
        summary=summary,
        errors=errors,
        correct_connections=correct_conns,
        incorrect_connections=incorrect_conns,
        node_type_ok=node_type_ok,
        arrangement_ok=arrangement_ok,
        pointer_directions_ok=pointer_directions_ok,
        head_connection_ok=head_ok,
        end_or_circular_ok=end_or_circular_ok,
        forward_ratio=forward_ratio,
        backward_ratio=backward_ratio,
        traversal_order=traversal_order,
    )
