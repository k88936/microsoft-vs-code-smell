import ast
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))

from test_utils import (
    collect_class_def_from_module,
    collect_func_def_from_module,
    collect_func_calls_from_func_def,
)

SOURCE_PATH = Path(__file__).resolve().parents[1] / "task.py"

FLAG_PARAMS = ("home_lawn_security", "roll_some_heads", "sunny_days")


def _get_func_params(func: ast.FunctionDef) -> list[str]:
    return [arg.arg for arg in func.args.args]


def _get_param_annotation(arg: ast.arg) -> str | None:
    return arg.annotation.id if isinstance(arg.annotation, ast.Name) else None


def _find_param_by_annotation(func: ast.FunctionDef, annotation: str) -> ast.arg | None:
    """The parameter carrying `annotation`, whatever the student named it."""
    for arg in func.args.args:
        if _get_param_annotation(arg) == annotation:
            return arg
    return None


class LongParameterListRefactorTest(unittest.TestCase):
    source_text: str

    @classmethod
    def setUpClass(cls) -> None:
        cls.source_text = SOURCE_PATH.read_text(encoding="utf-8")
        cls.module = ast.parse(cls.source_text)

    def test_achievement_gathers_the_flag_parameters(self):
        cls_node = collect_class_def_from_module(self.module).get("Achievement")
        self.assertIsNotNone(cls_node, "Achievement should still exist")
        fields = {
            node.target.id
            for node in cls_node.body
            if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name)
        }
        for flag in FLAG_PARAMS:
            self.assertIn(flag, fields, f"Achievement should hold the {flag} flag")

    def test_print_achievement_shortens_parameter_list(self):
        func = collect_func_def_from_module(self.module).get("print_achievement")
        self.assertIsNotNone(func, "print_achievement should still exist")
        params = _get_func_params(func)
        for flag in FLAG_PARAMS:
            self.assertNotIn(flag, params,
                             f"{flag} should be grouped into the Achievement parameter")
        self.assertNotIn("achievement_score", params,
                         "achievement_score should be removed and replaced with a query")
        self.assertNotIn("score", params,
                         "score should be removed and replaced with a query")
        self.assertIsNotNone(
            _find_param_by_annotation(func, "Achievement"),
            "print_achievement should take a parameter annotated with Achievement")
        self.assertEqual(len(params), 2,
                         "print_achievement should take a user name and an Achievement")

    def test_print_achievement_calls_evaluate_achievement(self):
        func = collect_func_def_from_module(self.module).get("print_achievement")
        self.assertIsNotNone(func, "print_achievement should still exist")
        calls = collect_func_calls_from_func_def(func)
        self.assertIn("evaluate_achievement", calls,
                      "print_achievement should call evaluate_achievement (replace score param with query)")

    def test_announce_new_achievement_shortens_parameter_list(self):
        func = collect_func_def_from_module(self.module).get("announce_new_achievement")
        self.assertIsNotNone(func, "announce_new_achievement should still exist")
        params = _get_func_params(func)
        for flag in FLAG_PARAMS:
            self.assertNotIn(flag, params,
                             f"{flag} should be grouped into the Achievement parameter")
        self.assertIsNotNone(
            _find_param_by_annotation(func, "Achievement"),
            "announce_new_achievement should take a parameter annotated with Achievement")
        self.assertEqual(len(params), 2,
                         "announce_new_achievement should take a user name and an Achievement")

    def test_evaluate_achievement_takes_single_parameter(self):
        func = collect_func_def_from_module(self.module).get("evaluate_achievement")
        self.assertIsNotNone(func, "evaluate_achievement should still exist")
        self.assertEqual(len(func.args.args), 1,
                         "evaluate_achievement should take a single Achievement parameter")
        self.assertIsNotNone(
            _find_param_by_annotation(func, "Achievement"),
            "evaluate_achievement should take a parameter annotated with Achievement")
