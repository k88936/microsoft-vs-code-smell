import ast
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))

from Couplers.FeatureEnvy.practice.car import Car
from test_utils import (
    collect_attr_acc_from_func_def,
    collect_method_from_class_in_module,
)

CAR_SOURCE_PATH = Path(__file__).resolve().parents[1] / "car.py"
DRIVER_SOURCE_PATH = Path(__file__).resolve().parents[1] / "driver.py"


class FindMoreAppropriateClassesForMethodsTest(unittest.TestCase):
    car_source_text: str
    driver_source_text: str

    @classmethod
    def setUpClass(cls) -> None:
        cls.car_source_text = CAR_SOURCE_PATH.read_text(encoding="utf-8")
        cls.driver_source_text = DRIVER_SOURCE_PATH.read_text(encoding="utf-8")

    def test_start_method_moved_to_car_class(self):
        car_tree = ast.parse(self.car_source_text)
        driver_tree = ast.parse(self.driver_source_text)

        self.assertIsNotNone(
            collect_method_from_class_in_module(car_tree, "Car", "start"),
            'Please, move the "start" method to Car class',
        )
        self.assertIsNone(
            collect_method_from_class_in_module(driver_tree, "Driver", "_start"),
            'Please, remove the "_start" method from Driver class',
        )

    def test_stop_method_moved_to_car_class(self):
        car_tree = ast.parse(self.car_source_text)
        driver_tree = ast.parse(self.driver_source_text)

        self.assertIsNotNone(
            collect_method_from_class_in_module(car_tree, "Car", "stop"),
            'Please, move the "stop" method to Car class',
        )
        self.assertIsNone(
            collect_method_from_class_in_module(driver_tree, "Driver", "_stop"),
            'Please, remove the "_stop" method from Driver class',
        )

    def test_drive_to_delegates_to_car_start_and_stop(self):
        driver_tree = ast.parse(self.driver_source_text)
        drive_to = collect_method_from_class_in_module(driver_tree, "Driver", "drive_to")

        self.assertIsNotNone(
            drive_to,
            'Please, keep the "drive_to" method in Driver class',
        )
        called_attributes = collect_attr_acc_from_func_def(drive_to)
        self.assertIn(
            "start",
            called_attributes,
            'Please, update "drive_to" to call self._car.start()',
        )
        self.assertIn(
            "stop",
            called_attributes,
            'Please, update "drive_to" to call self._car.stop()',
        )

    def test_car_start_sets_the_driving_state(self):
        car = Car(5)

        car.start()

        self.assertFalse(car.brake, "car brake should be off while driving")
        self.assertTrue(car.engine_started, "car engine should be on while driving")
        self.assertGreater(car.gear, 0, "car gear should be greater than 0 while driving")

    def test_car_stop_parks_the_car(self):
        car = Car(5)
        car.start()

        car.stop()

        self.assertTrue(car.brake, "car brake should be on after stop")
        self.assertFalse(car.engine_started, "car engine should be off after stop")
        self.assertEqual(car.gear, 0, "car gear should be 0 after stop")
