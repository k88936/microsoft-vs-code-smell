import ast
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))

from test_utils import collect_class_def_from_module

SOURCE_PATH = Path(__file__).resolve().parents[1] / "task.py"


class MiddleManCodeSmellTest(unittest.TestCase):
    source_text: str

    @classmethod
    def setUpClass(cls) -> None:
        cls.source_text = SOURCE_PATH.read_text(encoding="utf-8")

    def test_middle_man_class_removed(self):
        tree = ast.parse(self.source_text)
        classes = collect_class_def_from_module(tree)

        self.assertNotIn("MiddleMan", classes, 'Please, remove "MiddleMan" class')
