"""Tests for drawing the pet and sending it to the screen."""

import unittest

import art
from animations import ANIMATIONS
from display import ROW_OFFSET, WRITE_PIXELS, Display, to_rgb565
from fakes import FakePin, FakeScreen
from pose import Pose
from render import CELL_PIXELS, GRID_HEIGHT, GRID_WIDTH, render


class RenderTest(unittest.TestCase):
    def test_every_animation_draws_a_full_grid(self):
        for name, steps in ANIMATIONS.items():
            for number, (pose, _) in enumerate(steps):
                with self.subTest(animation=name, step=number):
                    frame = render(pose, 50)
                    self.assertEqual(len(frame), GRID_WIDTH * GRID_HEIGHT)
                    self.assertLess(max(frame), len(art.PALETTE))

    def test_percent_is_shown_and_clamped(self):
        self.assertEqual(render(Pose(), -5), render(Pose(), 0))
        self.assertEqual(render(Pose(), 250), render(Pose(), 100))
        self.assertNotEqual(render(Pose(), 41), render(Pose(), 42))

    def test_leaning_moves_the_flower_but_not_the_face(self):
        upright, leaning = render(Pose(), 42), render(Pose(), 42, lean=2)
        face = 20 * GRID_WIDTH  # The face starts below the grass on the cat's head.
        self.assertNotEqual(upright[:face], leaning[:face])
        self.assertEqual(upright[face:], leaning[face:])

    def test_pose_lean_adds_to_the_sway(self):
        self.assertEqual(render(Pose(lean=1), 42, lean=1), render(Pose(), 42, lean=2))

    def test_stem_slants_evenly_up_to_the_flower(self):
        # Where the stem starts in each row, from just under the flower down to the head.
        for lean, expected in [
            (0, [0, 0, 0, 0, 0, 0]),
            (1, [1, 1, 1, 0, 0, 0]),
            (2, [2, 2, 1, 1, 0, 0]),
            (-2, [-2, -2, -1, -1, 0, 0]),
        ]:
            with self.subTest(lean=lean):
                frame = render(Pose(), 42, lean)
                rows = [frame[y * GRID_WIDTH : (y + 1) * GRID_WIDTH] for y in range(10, 16)]
                self.assertEqual([row.index(art.STEM) - 24 for row in rows], expected)


class DisplayTest(unittest.TestCase):
    def setUp(self):
        dc, cs = FakePin(), FakePin()
        self.backlight = FakePin()
        self.screen = FakeScreen(dc, cs)
        self.display = Display(
            self.screen, dc, cs, FakePin(), self.backlight, sleep_ms=lambda ms: None
        )
        self.display.begin()

    def assert_screen_shows(self, frame):
        for y in range(GRID_HEIGHT * CELL_PIXELS):
            row = y // CELL_PIXELS * GRID_WIDTH
            expected = [
                to_rgb565(art.PALETTE[frame[row + x // CELL_PIXELS]])
                for x in range(GRID_WIDTH * CELL_PIXELS)
            ]
            self.assertEqual(self.screen.memory[y + ROW_OFFSET], expected)

    def test_colours_are_converted_for_the_screen(self):
        self.assertEqual(to_rgb565(0xFF0000), b"\xf8\x00")
        self.assertEqual(to_rgb565(0x00FF00), b"\x07\xe0")
        self.assertEqual(to_rgb565(0x0000FF), b"\x00\x1f")

    def test_backlight_waits_for_the_first_picture(self):
        self.assertEqual(self.backlight.level, 0)
        self.display.show(render(Pose(), 42))
        self.assertEqual(self.backlight.level, 1)

    def test_screen_matches_each_frame(self):
        for pose in [Pose(), Pose(eyes="closed"), Pose(scene="dry", flower="wilted")]:
            frame = render(pose, 42)
            self.display.show(frame)
            self.assert_screen_shows(frame)

    def test_only_changed_rows_are_sent(self):
        self.display.show(render(Pose(), 42))
        self.screen.commands.clear()
        self.display.show(render(Pose(), 42))
        self.assertEqual(self.screen.commands, [])
        self.display.show(render(Pose(eyes="closed"), 42))
        rows_sent = self.screen.commands.count(WRITE_PIXELS)
        self.assertTrue(0 < rows_sent <= 10, rows_sent)
