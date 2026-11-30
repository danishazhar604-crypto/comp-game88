"""Challenge definitions, progressive hint system, and all 5 game modes."""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional, Tuple

from .linked_list_engine import LinkedListModel, LinkedListType


class GameMode(str, Enum):
    BUILD = "build"
    MYSTERY = "mystery"
    REPAIR = "repair"
    TRAVERSAL = "traversal"
    RANDOM = "random"

    @property
    def title(self) -> str:
        return {
            GameMode.BUILD: "Build Mode",
            GameMode.MYSTERY: "Mystery Mode",
            GameMode.REPAIR: "Repair Mode",
            GameMode.TRAVERSAL: "Traversal Mode",
            GameMode.RANDOM: "Random Challenge",
        }[self]

    @property
    def description(self) -> str:
        return {
            GameMode.BUILD: "Construct each Linked List from scratch using the right nodes and pointers.",
            GameMode.MYSTERY: "Read the structural clues, identify the Linked List type, and build it.",
            GameMode.REPAIR: "Inspect a broken Linked List and fix missing or wrong pointer links.",
            GameMode.TRAVERSAL: "Step interactively through nodes forward, backward, or around loops.",
            GameMode.RANDOM: "Solve dynamically generated node values and Linked List configurations.",
        }[self]


@dataclass
class ChallengeSpec:
    challenge_id: str
    title: str
    list_type: LinkedListType
    instruction: str
    mystery_clues: str
    expected_values: List[str]
    expected_display: str
    illustration_file: str
    allowed_summary: str
    hints: List[str]
    mode: GameMode = GameMode.BUILD
    # Optional defect description for Repair Mode
    repair_brief: str = ""


CORE_CHALLENGES: List[ChallengeSpec] = [
    ChallengeSpec(
        challenge_id="ch1_singly",
        title="Challenge 1: Singly Linked List",
        list_type=LinkedListType.SINGLY,
        instruction="Create a one-way path from START to END. Every node must connect forward only.",
        mystery_clues="Clues: 2 fields per node (Data + Next). One-way forward traversal. Terminates at NULL.",
        expected_values=["A", "B", "C", "D"],
        expected_display="HEAD → A → B → C → D → NULL",
        illustration_file="singly_illustration.png",
        allowed_summary="Singly Nodes · Forward Arrows (→) · HEAD · NULL",
        hints=[
            "Each node contains two fields.",
            "Use Data and Next. Movement is forward only.",
            "Link HEAD → A → B → C → D, then point D's Next to NULL.",
        ],
        repair_brief="Repair this Singly Linked List: fix the missing forward link and terminate the last node at NULL.",
    ),
    ChallengeSpec(
        challenge_id="ch2_doubly",
        title="Challenge 2: Doubly Linked List",
        list_type=LinkedListType.DOUBLY,
        instruction="Create a path that allows forward and backward movement.",
        mystery_clues="Clues: 3 fields per node (Prev + Data + Next). Move both ways. Both ends terminate at NULL.",
        expected_values=["A", "B", "C", "D"],
        expected_display="NULL ⇄ A ⇄ B ⇄ C ⇄ D ⇄ NULL",
        illustration_file="doubly_illustration.png",
        allowed_summary="Doubly Nodes · Prev/Next/Bidirectional (↔) · HEAD · NULL",
        hints=[
            "Think about how the previous node is referenced.",
            "Every node needs Prev and Next connections.",
            "Set A.Prev = NULL, D.Next = NULL, and connect every adjacent pair in both directions.",
        ],
        repair_brief="Repair this Doubly Linked List: restore the missing Prev pointers and outer NULL endpoints.",
    ),
    ChallengeSpec(
        challenge_id="ch3_circular_singly",
        title="Challenge 3: Circular Singly Linked List",
        list_type=LinkedListType.CIRCULAR_SINGLY,
        instruction="Create a one-way path that connects the final node back to the starting node.",
        mystery_clues="Clues: 2 fields per node. Forward movement only. No NULL endpoint — forms a continuous loop.",
        expected_values=["A", "B", "C", "D"],
        expected_display="HEAD → A → B → C → D → HEAD",
        illustration_file="circular_illustration.png",
        allowed_summary="Singly Nodes · Forward Arrows (→) · Circular Connector (↻) · HEAD",
        hints=[
            "Should the last node end at NULL?",
            "Connect the last node to the first node.",
            "Link HEAD → A → B → C → D, then connect D.Next back to A using the Circular Connector (↻).",
        ],
        repair_brief="Repair this Circular Singly Linked List: complete the chain and loop the final node back to HEAD.",
    ),
    ChallengeSpec(
        challenge_id="ch4_circular_doubly",
        title="Challenge 4: Circular Doubly Linked List",
        list_type=LinkedListType.CIRCULAR_DOUBLY,
        instruction="Create a circular path that supports both forward and backward movement.",
        mystery_clues="Clues: 3 fields per node. Bidirectional links everywhere. Last links to first, and first links back to last — no NULL.",
        expected_values=["A", "B", "C", "D"],
        expected_display="A ⇄ B ⇄ C ⇄ D ⇄ A",
        illustration_file="circular_doubly_illustration.png",
        allowed_summary="Doubly Nodes · Prev/Next/Bidirectional (↔) · Circular Return (↻) · HEAD",
        hints=[
            "Every node needs both Prev and Next, with no NULL endpoint.",
            "Connect adjacent nodes bidirectionally, then close the loop in both directions.",
            "Link D.Next → A AND A.Prev → D so traversal works clockwise and counter-clockwise.",
        ],
        repair_brief="Repair this Circular Doubly Linked List: fix the broken backward pointer and close both circular return links.",
    ),
]


def get_challenge_by_type(list_type: LinkedListType, mode: GameMode = GameMode.BUILD) -> ChallengeSpec:
    for ch in CORE_CHALLENGES:
        if ch.list_type == list_type:
            return ChallengeSpec(
                challenge_id=ch.challenge_id,
                title=ch.title,
                list_type=ch.list_type,
                instruction=ch.mystery_clues if mode == GameMode.MYSTERY else (ch.repair_brief if mode == GameMode.REPAIR else ch.instruction),
                mystery_clues=ch.mystery_clues,
                expected_values=list(ch.expected_values),
                expected_display=ch.expected_display,
                illustration_file=ch.illustration_file,
                allowed_summary=ch.allowed_summary,
                hints=list(ch.hints),
                mode=mode,
                repair_brief=ch.repair_brief,
            )
    raise ValueError(f"Unknown LinkedListType: {list_type}")


def generate_random_challenge(seed: Optional[int] = None) -> ChallengeSpec:
    """Generate a guaranteed-solvable random Linked List challenge with varied values."""
    rng = random.Random(seed)
    list_type = rng.choice(list(LinkedListType))
    pool = rng.choice([
        ["A", "B", "C", "D"],
        ["A", "B", "C", "D", "E"],
        ["10", "20", "30", "40"],
        ["10", "20", "30"],
    ])
    count = rng.choice([3, 4]) if len(pool) >= 4 else len(pool)
    values = pool[:count]
    base = get_challenge_by_type(list_type, mode=GameMode.RANDOM)

    if list_type == LinkedListType.SINGLY:
        disp = "HEAD → " + " → ".join(values) + " → NULL"
    elif list_type == LinkedListType.DOUBLY:
        disp = "NULL ⇄ " + " ⇄ ".join(values) + " ⇄ NULL"
    elif list_type == LinkedListType.CIRCULAR_SINGLY:
        disp = "HEAD → " + " → ".join(values) + " → HEAD"
    else:
        disp = " ⇄ ".join(values) + f" ⇄ {values[0]}"

    base.challenge_id = f"random_{list_type.value}_{count}"
    base.title = f"Random Challenge: {list_type.display_name}"
    base.expected_values = values
    base.expected_display = disp
    return base


def build_valid_model(challenge: ChallengeSpec) -> LinkedListModel:
    """Build a fully valid LinkedListModel for Traversal Mode or verification."""
    model = LinkedListModel(challenge.list_type)
    lt = challenge.list_type
    node_kind = "singly_node" if lt in (LinkedListType.SINGLY, LinkedListType.CIRCULAR_SINGLY) else "doubly_node"
    ids: List[str] = []

    for i, val in enumerate(challenge.expected_values):
        nid = f"n_{i}"
        model.add_node(nid, val, node_kind, slot_index=i)
        ids.append(nid)

    if not ids:
        return model

    model.set_head(ids[0])
    for i in range(len(ids) - 1):
        if lt in (LinkedListType.SINGLY, LinkedListType.CIRCULAR_SINGLY):
            model.connect_next(ids[i], ids[i + 1])
        else:
            model.connect_bidirectional(ids[i], ids[i + 1])

    if lt == LinkedListType.SINGLY:
        model.connect_next(ids[-1], None)
    elif lt == LinkedListType.DOUBLY:
        model.connect_prev(ids[0], None)
        model.connect_next(ids[-1], None)
    elif lt == LinkedListType.CIRCULAR_SINGLY:
        model.connect_next(ids[-1], ids[0])
    elif lt == LinkedListType.CIRCULAR_DOUBLY:
        model.connect_next(ids[-1], ids[0])
        model.connect_prev(ids[0], ids[-1])

    return model


def build_repair_model(challenge: ChallengeSpec) -> LinkedListModel:
    """Build a partially broken LinkedListModel for Repair Mode."""
    model = build_valid_model(challenge)
    lt = challenge.list_type
    ids = [f"n_{i}" for i in range(len(challenge.expected_values))]
    if len(ids) < 3:
        return model

    if lt == LinkedListType.SINGLY:
        # Break middle forward pointer and omit NULL marker on tail
        model.disconnect_next(ids[1])
        model.null_next_marked.discard(ids[-1])
    elif lt == LinkedListType.DOUBLY:
        # Break backward pointer on node 2 and omit first Prev=NULL
        model.disconnect_prev(ids[2])
        model.null_prev_marked.discard(ids[0])
    elif lt == LinkedListType.CIRCULAR_SINGLY:
        # Break circular return link
        model.disconnect_next(ids[-1])
    elif lt == LinkedListType.CIRCULAR_DOUBLY:
        # Break both circular return links + one backward pointer
        model.disconnect_next(ids[-1])
        model.disconnect_prev(ids[0])
        model.disconnect_prev(ids[2])

    return model


class HintManager:
    """Progressive hint dispenser that reveals one hint at a time."""

    def __init__(self, hints: List[str]) -> None:
        self._hints = list(hints)
        self._index = 0

    @property
    def hints_used(self) -> int:
        return self._index

    @property
    def remaining(self) -> int:
        return max(0, len(self._hints) - self._index)

    def next_hint(self) -> Tuple[int, str]:
        if not self._hints:
            return 0, "Check your node types and pointer directions carefully."
        if self._index < len(self._hints):
            hint_text = self._hints[self._index]
            self._index += 1
            return self._index, hint_text
        return self._index, self._hints[-1]
