import sys
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parents[4]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

PRACTICE_DIR = Path(__file__).resolve().parents[1]
if str(PRACTICE_DIR) not in sys.path:
    sys.path.insert(0, str(PRACTICE_DIR))

from ChangePreventers.ShotgunSurgery.practice.thu_info_cli import main  # noqa: E402
from test_utils import call_and_capture_stdout  # noqa: E402

STUDENT_NAME = "王小明"


def run_cli(command: str, lang: str) -> str:
    argv = [
        "thu_info_cli",
        "--id",
        "2024000000",
        "--name",
        STUDENT_NAME,
        "--lang",
        lang,
        command,
    ]
    with mock.patch.object(sys, "argv", argv):
        return call_and_capture_stdout(main)


class TestCase(unittest.TestCase):
    """The CLI must keep printing the same thing before and after the refactor."""

    def test_en(self):
        output = run_cli("dorm", "en") + run_cli("sports", "en")

        self.assertIn(STUDENT_NAME, output)
        self.assertIn("dorm", output)
        self.assertIn("swim", output)

    def test_zh(self):
        output = run_cli("dorm", "zh") + run_cli("sports", "zh")

        self.assertIn(STUDENT_NAME, output)
        self.assertIn("宿舍", output)
        self.assertIn("游泳", output)
