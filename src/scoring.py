"""100-point scoring engine, achievement badges, and Classroom Mode team scoreboard."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Tuple

from .validation import PathValidationResult


@dataclass
class ScoreBreakdown:
    node_type_marks: int        # / 20
    arrangement_marks: int      # / 20
    pointer_dir_marks: int      # / 25
    head_marks: int             # / 15
    end_circular_marks: int     # / 20
    total: int                  # / 100
    badge_title: str
    badge_file: str
    areas_to_improve: List[str] = field(default_factory=list)


def get_achievement_badge(percentage: float) -> Tuple[str, str]:
    """Return (badge_title, badge_filename) for a score percentage."""
    if percentage >= 90.0:
        return "Linked List Master", "linked_list_master.png"
    if percentage >= 75.0:
        return "Pointer Expert", "pointer_expert.png"
    if percentage >= 55.0:
        return "Skilled Builder", "skilled_builder.png"
    return "Keep Practicing", "keep_practicing.png"


def calculate_score(result: PathValidationResult) -> ScoreBreakdown:
    """
    Calculate score out of 100 using the exact rubric:
      - Correct node type:          20
      - Correct node arrangement:   20
      - Pointer directions:         25
      - START / HEAD connections:   15
      - NULL / Circular links:      20
    """
    node_marks = 20 if result.node_type_ok else 0
    arr_marks = 20 if result.arrangement_ok else 0
    dir_ratio = (result.forward_ratio + result.backward_ratio) / 2.0
    ptr_marks = 25 if result.pointer_directions_ok else int(round(25 * dir_ratio))
    head_marks = 15 if result.head_connection_ok else 0
    end_marks = 20 if result.end_or_circular_ok else 0

    total = node_marks + arr_marks + ptr_marks + head_marks + end_marks
    badge_title, badge_file = get_achievement_badge(float(total))

    improve: List[str] = []
    if node_marks < 20:
        improve.append("Match the required node type (Singly vs. Doubly) and node count.")
    if arr_marks < 20:
        improve.append("Verify the sequential order of node values from START to END.")
    if ptr_marks < 25:
        improve.append("Check all forward (Next) and backward (Prev) pointer directions.")
    if head_marks < 15:
        improve.append("Ensure HEAD points to the very first node in the structure.")
    if end_marks < 20:
        improve.append("Verify NULL endpoints for linear lists or return links to HEAD for circular lists.")

    return ScoreBreakdown(
        node_type_marks=node_marks,
        arrangement_marks=arr_marks,
        pointer_dir_marks=ptr_marks,
        head_marks=head_marks,
        end_circular_marks=end_marks,
        total=total,
        badge_title=badge_title,
        badge_file=badge_file,
        areas_to_improve=improve,
    )


@dataclass
class TeamStats:
    name: str
    total_score: int = 0
    levels_completed: int = 0
    correct_connections: int = 0
    incorrect_connections: int = 0
    hints_used: int = 0


class ClassroomSession:
    """Manages Individual or 2-, 3-, or 4-Team Classroom Mode turns and live scoreboard."""

    def __init__(self, team_names: List[str]) -> None:
        clean_names = [n.strip() or f"Team {i + 1}" for i, n in enumerate(team_names)]
        if not clean_names:
            clean_names = ["Student"]
        self.teams: List[TeamStats] = [TeamStats(name=n) for n in clean_names]
        self.current_team_index: int = 0

    @property
    def is_team_mode(self) -> bool:
        return len(self.teams) > 1

    @property
    def current_team(self) -> TeamStats:
        return self.teams[self.current_team_index]

    def record_turn(self, score: int, correct_conns: int, incorrect_conns: int, hints_used: int, completed: bool) -> None:
        t = self.current_team
        t.total_score += score
        t.correct_connections += correct_conns
        t.incorrect_connections += incorrect_conns
        t.hints_used += hints_used
        if completed:
            t.levels_completed += 1

    def next_turn(self) -> TeamStats:
        self.current_team_index = (self.current_team_index + 1) % len(self.teams)
        return self.current_team

    def ranked_teams(self) -> List[TeamStats]:
        return sorted(self.teams, key=lambda t: (-t.total_score, t.hints_used, -t.levels_completed))
