import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))

from ObjectOrientationAbusers.RefusedBequest.practice.task import (
    Image,
    Rectangle,
    Vec2,
)
from test_utils import call_and_capture_stdout


class RegressionTest(unittest.TestCase):
    """Behaviour that must survive the interface extraction.

    Rectangle and Image keep the same draw/move results, and the feature each
    one really supports (resize for Rectangle, scale/chop for Image) still works.
    """

    def _rectangle(self) -> Rectangle:
        rectangle = Rectangle()
        rectangle.pos = Vec2(0, 0)
        rectangle.size = Vec2(2, 2)
        rectangle.color = 7
        return rectangle

    def _image(self, scale: float = 1.0) -> Image:
        image = Image()
        image.pos = Vec2(0, 0)
        image.scale = scale
        image.data = [[1, 2], [3, 4]]
        image.view_left_top = Vec2(0, 0)
        image.view_right_bottom = Vec2(2, 2)
        return image

    def test_rectangle_draw_prints_every_pixel(self):
        output = call_and_capture_stdout(self._rectangle().draw)
        self.assertEqual(
            output,
            "draw pixel(0,0):7\n"
            "draw pixel(0,1):7\n"
            "draw pixel(1,0):7\n"
            "draw pixel(1,1):7\n",
        )

    def test_rectangle_move_updates_position(self):
        rectangle = self._rectangle()
        rectangle.move(Vec2(3, 4))
        self.assertEqual(rectangle.pos, Vec2(3, 4))

    def test_rectangle_resize_updates_size(self):
        rectangle = self._rectangle()
        rectangle.resize(Vec2(5, 6))
        self.assertEqual(rectangle.size, Vec2(5, 6))

    def test_image_draw_prints_mapped_pixels(self):
        output = call_and_capture_stdout(self._image().draw)
        self.assertEqual(
            output,
            "draw pixel(0,0):1\n"
            "draw pixel(0,1):2\n"
            "draw pixel(1,0):3\n"
            "draw pixel(1,1):4\n",
        )

    def test_image_move_updates_position(self):
        image = self._image()
        image.move(Vec2(1, 1))
        self.assertEqual(image.pos, Vec2(1, 1))

    def test_image_scale_changes_draw_positions(self):
        output = call_and_capture_stdout(self._image(scale=2.0).draw)
        self.assertEqual(
            output,
            "draw pixel(0,0):1\n"
            "draw pixel(0,2):2\n"
            "draw pixel(2,0):3\n"
            "draw pixel(2,2):4\n",
        )

    def test_image_chop_updates_view(self):
        image = self._image()
        image.chop(Vec2(0, 0), Vec2(1, 1))
        self.assertEqual(image.view_left_top, Vec2(0, 0))
        self.assertEqual(image.view_right_bottom, Vec2(1, 1))
