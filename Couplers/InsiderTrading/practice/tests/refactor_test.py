import ast
import sys
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(PROJECT_ROOT))

from test_utils import (  # noqa: E402
    collect_class_def_from_module,
    collect_method_from_class_in_module,
)


SOURCE_PATH = Path(__file__).resolve().parents[1] / "task.py"


def _referenced_names(node: ast.AST) -> set[str]:
    names = {child.id for child in ast.walk(node) if isinstance(child, ast.Name)}
    names.update(
        child.attr for child in ast.walk(node) if isinstance(child, ast.Attribute)
    )
    return names


class ObserverRefactorTest(unittest.TestCase):
    source_text: str
    module: ast.Module
    classes: dict[str, ast.ClassDef]

    @classmethod
    def setUpClass(cls) -> None:
        cls.source_text = SOURCE_PATH.read_text(encoding="utf-8")
        cls.module = ast.parse(cls.source_text)
        cls.classes = collect_class_def_from_module(cls.module)

    def _require_class(self, class_name: str) -> ast.ClassDef:
        class_node = self.classes.get(class_name)
        self.assertIsNotNone(
            class_node,
            f'Expected a "{class_name}" class in task.py.',
        )
        return class_node

    def _require_method(self, class_name: str, method_name: str) -> ast.FunctionDef:
        method = collect_method_from_class_in_module(
            self.module,
            class_name=class_name,
            method_name=method_name,
        )
        self.assertIsNotNone(
            method,
            f'Expected "{class_name}.{method_name}" to be defined.',
        )
        return method

    def test_achievement_system_handles_the_defeat_event(self) -> None:
        # Any event type is fine as long as the achievement reacts to notifications.
        self._require_method("AchievementSystem", "on_notify")

    def test_physics_constructor_has_no_achievement_dependency(self) -> None:
        constructor = self._require_method("PhysicsSystem", "__init__")
        parameters = [argument.arg for argument in constructor.args.args]

        self.assertEqual(
            parameters,
            ["self"],
            "PhysicsSystem.__init__ should not receive AchievementSystem; construct physics "
            "independently and subscribe observers from main().",
        )

    def test_physics_publishes_the_defeat_event(self) -> None:
        resolve = self._require_method("PhysicsSystem", "resolve_hit_events")
        defeat_notifications = [
            call
            for call in ast.walk(resolve)
            if isinstance(call, ast.Call)
            and isinstance(call.func, ast.Attribute)
            and call.func.attr == "notify"
            and isinstance(call.func.value, ast.Attribute)
            and isinstance(call.func.value.value, ast.Name)
            and call.func.value.value.id == "self"
            and len(call.args) == 1
            and isinstance(call.args[0], ast.Call)
        ]

        self.assertTrue(
            defeat_notifications,
            "When a zombie's health first reaches zero, PhysicsSystem should publish an "
            "event through its observer subject's notify().",
        )

    def test_physics_contains_no_achievement_policy(self) -> None:
        resolve = self._require_method("PhysicsSystem", "resolve_hit_events")
        referenced = _referenced_names(resolve)

        for forbidden_name in (
            "AchievementSystem",
            "SPUDOW",
            "POTATO_MINE",
        ):
            self.assertNotIn(
                forbidden_name,
                referenced,
                f'PhysicsSystem.resolve_hit_events still references "{forbidden_name}". '
                "Move achievement-specific decisions to AchievementSystem.on_notify.",
            )

    def test_main_subscribes_an_observer(self) -> None:
        main = next(
            (
                node
                for node in self.module.body
                if isinstance(node, ast.FunctionDef) and node.name == "main"
            ),
            None,
        )
        self.assertIsNotNone(main, 'Expected a top-level "main" function.')

        subscription_calls = [
            call
            for call in ast.walk(main)
            if isinstance(call, ast.Call)
            and isinstance(call.func, ast.Attribute)
            and call.func.attr == "add_observer"
        ]
        self.assertTrue(
            subscription_calls,
            "main() should connect the independent systems by subscribing an observer.",
        )
