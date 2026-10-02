import inspect
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))

from Bloaters.LongParameterList.practice.task import Achievement, print_achievement
from test_utils import call_and_capture_stdout

# The starter prints a colon after score and a trailing space after each comma,
# so a behaviour-preserving refactor must keep them.
EXPECTED_OUTPUT = (
    "Crazy Dave\n"
    "home_lawn_security: True, \n"
    "roll_some_heads: False, \n"
    "sunny_days: True, \n"
    "score: 5\n"
    "\n"
)


class RegressionTest(unittest.TestCase):
    def test_print_achievement_output_is_preserved(self):
        parameters = inspect.signature(print_achievement).parameters
        if len(parameters) > 2:
            # The starter still passes each flag and the score separately.
            output = call_and_capture_stdout(
                print_achievement, "Crazy Dave", True, False, True, 5
            )
        else:
            # After the refactor the flags travel inside an Achievement.
            achievement = Achievement(
                home_lawn_security=True, roll_some_heads=False, sunny_days=True
            )
            output = call_and_capture_stdout(
                print_achievement, "Crazy Dave", achievement
            )
        self.assertEqual(EXPECTED_OUTPUT, output)
