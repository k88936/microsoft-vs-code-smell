import ast
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))

from test_utils import (
    collect_func_def_from_module,
    collect_func_calls_from_func_def,
    collect_str_constants_from_func_def,
    get_attribute_accesses,
)

SOURCE_PATH = Path(__file__).resolve().parents[1] / "thu_info_cli.py"

FORBIDDEN_TRANSLATIONS = ("宿舍", "游泳")

I18N_KEYS_IN_FUNC = {
    "get_dorm_info": ("DORM_SCORE", "DORM_STARS"),
    "get_sports_info": ("PASSED", "NOT_PASSED", "SWIM_RESULT", "SPORTS_SCORE"),
}


class ThuInfoCliRefactorTest(unittest.TestCase):
    source_text: str
    module: ast.Module

    @classmethod
    def setUpClass(cls) -> None:
        cls.source_text = SOURCE_PATH.read_text(encoding="utf-8")
        cls.module = ast.parse(cls.source_text)

    def _func(self, func_name: str) -> ast.FunctionDef:
        func = collect_func_def_from_module(self.module).get(func_name)
        self.assertIsNotNone(func, f"function '{func_name}' not found")
        return func

    def test_reuses_the_shared_i18n_module(self) -> None:
        imported: set[str] = set()
        for node in ast.walk(self.module):
            if isinstance(node, ast.ImportFrom) and (node.module or "").endswith("i18n"):
                imported.update(alias.name for alias in node.names)

        for name in ("t", "I18nKey"):
            with self.subTest(name=name):
                self.assertIn(
                    name,
                    imported,
                    f"'{name}' must come from the shared i18n module, not a private copy",
                )

    def test_no_hardcoded_translations_survive(self) -> None:
        for func_name in I18N_KEYS_IN_FUNC:
            with self.subTest(func_name=func_name):
                for text in collect_str_constants_from_func_def(self._func(func_name)):
                    for forbidden in FORBIDDEN_TRANSLATIONS:
                        self.assertNotIn(
                            forbidden,
                            text,
                            f"'{func_name}' still hardcodes '{forbidden}'",
                        )

    def test_translation_goes_through_t(self) -> None:
        for func_name in I18N_KEYS_IN_FUNC:
            with self.subTest(func_name=func_name):
                self.assertIn(
                    "t",
                    collect_func_calls_from_func_def(self._func(func_name)),
                    f"'{func_name}' must call t()",
                )

    def test_functions_reuse_the_shared_i18n_keys(self) -> None:
        for func_name, keys in I18N_KEYS_IN_FUNC.items():
            referenced = {
                attr
                for receiver, attr in get_attribute_accesses(self._func(func_name))
                if receiver == "I18nKey"
            }
            for key in keys:
                with self.subTest(func_name=func_name, key=key):
                    self.assertIn(
                        key,
                        referenced,
                        f"'{func_name}' must translate I18nKey.{key}, not a private copy",
                    )
