import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))

from Minigames.Loops.practice.task import compute_damage_from_sunshine


class RegressionTest(unittest.TestCase):
    def test_example_history(self):
        example_sunshine_input = [12.5, 25, 100, 200, 200, 25]
        result = compute_damage_from_sunshine(example_sunshine_input)
        self.assertEqual(result, 48)

    def test_empty_history_deals_no_damage(self):
        self.assertEqual(compute_damage_from_sunshine([]), 0)

    def test_history_below_threshold_deals_no_damage(self):
        self.assertEqual(compute_damage_from_sunshine([12.5, 25, 99]), 0)

    def test_history_reaching_threshold_deals_damage(self):
        self.assertEqual(compute_damage_from_sunshine([100, 200, 100]), 48)

    def test_threshold_is_inclusive(self):
        self.assertEqual(compute_damage_from_sunshine([99.9, 100]), 16)
