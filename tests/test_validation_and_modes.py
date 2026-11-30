"""Automated unit tests for immediate compatibility validation, scoring, hints, modes, classroom teams, and offline assets."""

import os
import unittest

from src.game_modes import (
    CORE_CHALLENGES,
    GameMode,
    HintManager,
    build_repair_model,
    build_valid_model,
    generate_random_challenge,
)
from src.linked_list_engine import LinkedListType
from src.resources import asset_path
from src.scoring import ClassroomSession, calculate_score
from src.sound_manager import SoundManager
from src.validation import (
    ARROW_BACKWARD,
    ARROW_BIDIRECTIONAL,
    ARROW_CIRCULAR,
    ARROW_FORWARD,
    DOUBLY_NODE,
    MARKER_HEAD,
    MARKER_NULL,
    SINGLY_NODE,
    validate_component_drop,
    validate_structure,
)


class TestValidationAndModes(unittest.TestCase):
    def test_immediate_rejection_singly(self) -> None:
        for bad in (DOUBLY_NODE, ARROW_BACKWARD, ARROW_BIDIRECTIONAL, ARROW_CIRCULAR):
            res = validate_component_drop(LinkedListType.SINGLY, bad)
            self.assertFalse(res.allowed, f"Expected {bad} to be rejected in Singly")
            self.assertEqual(res.badge, "Incorrect Component")
            self.assertIn("Data + Next", res.message)
        for good in (SINGLY_NODE, ARROW_FORWARD, MARKER_HEAD, MARKER_NULL):
            self.assertTrue(validate_component_drop(LinkedListType.SINGLY, good).allowed)

    def test_immediate_rejection_doubly(self) -> None:
        res = validate_component_drop(LinkedListType.DOUBLY, SINGLY_NODE)
        self.assertFalse(res.allowed)
        self.assertIn("Prev, Data and Next", res.message)
        self.assertFalse(validate_component_drop(LinkedListType.DOUBLY, ARROW_CIRCULAR).allowed)
        self.assertTrue(validate_component_drop(LinkedListType.DOUBLY, ARROW_BIDIRECTIONAL).allowed)

    def test_immediate_rejection_circular_no_null(self) -> None:
        r1 = validate_component_drop(LinkedListType.CIRCULAR_SINGLY, MARKER_NULL)
        self.assertFalse(r1.allowed)
        self.assertIn("does not terminate at NULL", r1.message)
        r2 = validate_component_drop(LinkedListType.CIRCULAR_DOUBLY, MARKER_NULL)
        self.assertFalse(r2.allowed)
        self.assertTrue(validate_component_drop(LinkedListType.CIRCULAR_SINGLY, ARROW_CIRCULAR).allowed)

    def test_all_four_challenges_valid_and_score_100(self) -> None:
        for ch in CORE_CHALLENGES:
            model = build_valid_model(ch)
            res = validate_structure(model, ch.expected_values)
            self.assertTrue(res.is_valid, f"{ch.title} failed: {res.errors}")
            score = calculate_score(res)
            self.assertEqual(score.total, 100)
            self.assertEqual(score.badge_title, "Linked List Master")

    def test_repair_mode_starts_broken_and_detects_missing_links(self) -> None:
        for ch in CORE_CHALLENGES:
            broken = build_repair_model(ch)
            res = validate_structure(broken, ch.expected_values)
            self.assertFalse(res.is_valid, f"Repair model for {ch.title} should start invalid")
            self.assertTrue(len(res.errors) >= 1)

    def test_random_challenge_always_solvable(self) -> None:
        for seed in range(20):
            ch = generate_random_challenge(seed=seed)
            model = build_valid_model(ch)
            res = validate_structure(model, ch.expected_values)
            self.assertTrue(res.is_valid, f"Random seed {seed} ({ch.list_type}) failed: {res.errors}")

    def test_progressive_hints(self) -> None:
        hm = HintManager(CORE_CHALLENGES[0].hints)
        self.assertEqual(hm.hints_used, 0)
        idx1, h1 = hm.next_hint()
        idx2, h2 = hm.next_hint()
        self.assertEqual(idx1, 1)
        self.assertEqual(idx2, 2)
        self.assertNotEqual(h1, h2)

    def test_classroom_team_turns_and_ranking(self) -> None:
        cs = ClassroomSession(["Alpha", "Beta", "Gamma"])
        self.assertTrue(cs.is_team_mode)
        cs.record_turn(80, 5, 1, 1, True)
        cs.next_turn()
        cs.record_turn(100, 6, 0, 0, True)
        cs.next_turn()
        cs.record_turn(60, 3, 2, 2, False)
        ranked = cs.ranked_teams()
        self.assertEqual([t.name for t in ranked], ["Beta", "Alpha", "Gamma"])

    def test_sound_default_muted_and_offline_assets_exist(self) -> None:
        sm = SoundManager()
        self.assertFalse(sm.enabled)
        required_assets = [
            ("images", "hero_illustration.png"),
            ("images", "singly_illustration.png"),
            ("images", "doubly_illustration.png"),
            ("images", "circular_illustration.png"),
            ("images", "circular_doubly_illustration.png"),
            ("images", "train_analogy.png"),
            ("icons", "app_icon.png"),
            ("icons", "app_icon.ico"),
            ("badges", "linked_list_master.png"),
            ("badges", "pointer_expert.png"),
            ("badges", "skilled_builder.png"),
            ("badges", "keep_practicing.png"),
            ("sounds", "node_added.wav"),
            ("sounds", "correct_connection.wav"),
            ("sounds", "incorrect_placement.wav"),
            ("sounds", "level_completed.wav"),
            ("sounds", "achievement_unlocked.wav"),
        ]
        for folder, fname in required_assets:
            self.assertTrue(os.path.exists(asset_path(folder, fname)), f"Missing offline asset: {folder}/{fname}")


if __name__ == "__main__":
    unittest.main()
