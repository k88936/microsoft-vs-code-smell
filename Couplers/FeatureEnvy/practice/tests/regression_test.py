import sys
import unittest
from pathlib import Path

PRACTICE_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = Path(__file__).resolve().parents[4]
for path in (PRACTICE_DIR, REPO_ROOT):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from Couplers.FeatureEnvy.practice.car import Car  # noqa: E402
from Couplers.FeatureEnvy.practice.driver import Driver  # noqa: E402
from test_utils import call_and_capture_stdout  # noqa: E402


class _RecordingDriver(Driver):
    """A Driver that remembers the car state while it is on the road."""

    def __init__(self, car: Car) -> None:
        super().__init__(car)
        self.states: list[tuple[bool, bool, int]] = []

    def _driving(self, destination: str) -> None:
        self.states.append(
            (self._car.engine_started, self._car.brake, self._car.gear)
        )
        super()._driving(destination)


class RegressionTest(unittest.TestCase):
    """Behaviour that must survive moving ``start``/``stop`` into ``Car``.

    ``Driver.drive_to`` is the public entry point, so every check here passes
    both before and after the refactor.
    """

    def test_drive_to_announces_start_and_arrival(self):
        driver = Driver(Car(5))

        output = call_and_capture_stdout(driver.drive_to, "Belgrade")

        self.assertIn("Start driving", output)
        self.assertIn("The driver is coming to Belgrade", output)
        self.assertIn("Arrived at destination", output)

    def test_drive_to_parks_the_car_again(self):
        car = Car(5)

        call_and_capture_stdout(Driver(car).drive_to, "Belgrade")

        self.assertTrue(car.brake, "car brake should be on after drive")
        self.assertFalse(car.engine_started, "car engine should be off after drive")
        self.assertEqual(car.gear, 0, "car gear should be 0 after drive")

    def test_drive_to_runs_the_engine_before_arriving(self):
        driver = _RecordingDriver(Car(5))

        call_and_capture_stdout(driver.drive_to, "Belgrade")

        self.assertEqual(
            driver.states,
            [(True, False, 1)],
            "the car should be running while the driver is on the road",
        )
