"""Tests for how each animation looks, using the drawn frames."""

import unittest

import art
from animations import ANIMATIONS
from fakes import ticks_diff
from flower import FlowerSway
from render import GRID_HEIGHT, GRID_WIDTH, render

# Regions of the grid, in cells: (left, top, right, bottom).
WHOLE_GRID = (0, 0, GRID_WIDTH, GRID_HEIGHT)
ABOVE_HEAD = (0, 0, GRID_WIDTH, 16)
EYES = (10, 28, 38, 38)
BELOW_EYES = (0, 38, GRID_WIDTH, GRID_HEIGHT)
CENTRE_X = GRID_WIDTH // 2


def draw(name, percent=50):
    """Draws every step of an animation."""
    return [render(pose, percent) for pose, _ in ANIMATIONS[name]]


def crop(frame, region):
    left, top, right, bottom = region
    return [
        bytes(frame[y * GRID_WIDTH + left : y * GRID_WIDTH + right]) for y in range(top, bottom)
    ]


def find(frame, colour, region=WHOLE_GRID):
    """Returns the (x, y) cells of a colour inside a region."""
    left, top, _, _ = region
    return [
        (left + x, top + y)
        for y, row in enumerate(crop(frame, region))
        for x, cell in enumerate(row)
        if cell == colour
    ]


def changed_cells(before, after):
    return [divmod(i, GRID_WIDTH)[::-1] for i, cell in enumerate(before) if cell != after[i]]


def is_inside(cells, region):
    left, top, right, bottom = region
    return all(left <= x < right and top <= y < bottom for x, y in cells)


class IdleTest(unittest.TestCase):
    def test_both_ears_twitch_evenly(self):
        up, folded = draw("ear_twitch")[:2]
        changed = changed_cells(up, folded)
        left = [cell for cell in changed if cell[0] < CENTRE_X]
        self.assertTrue(is_inside(changed, (0, 16, GRID_WIDTH, 24)))
        self.assertGreater(len(left), 0)
        self.assertEqual(len(left), len(changed) - len(left))

    def test_looking_around_moves_only_the_shine(self):
        ahead, left, _, right = draw("look_around")[:4]
        for name, frame in [("left", left), ("right", right)]:
            with self.subTest(looking=name):
                self.assertTrue(is_inside(changed_cells(ahead, frame), EYES))
                self.assertEqual(
                    len(find(frame, art.WHITE, EYES)), len(find(ahead, art.WHITE, EYES))
                )
        average_x = [
            sum(x for x, _ in find(frame, art.WHITE, EYES)) for frame in (left, ahead, right)
        ]
        self.assertTrue(average_x[0] < average_x[1] < average_x[2])

    def test_only_eyes_and_zs_move_during_sleep(self):
        frames = draw("sleep")
        self.assertEqual(len({tuple(crop(frame, EYES)) for frame in frames}), 2)
        for frame in frames:
            changed = changed_cells(frames[0], frame)
            self.assertTrue(
                all(is_inside([c], EYES) or is_inside([c], ABOVE_HEAD) for c in changed)
            )


class HappyTest(unittest.TestCase):
    def test_cat_sways_with_the_flower_trailing_behind(self):
        poses = [pose for pose, _ in ANIMATIONS["happy"]]
        self.assertEqual({pose.shift for pose in poses}, {-1, 0, 1})
        self.assertTrue(all(pose.shift * pose.lean < 0 for pose in poses if pose.shift))

    def test_hearts_float_up_on_both_sides(self):
        frames = draw("happy")
        for side in [(0, 0, CENTRE_X, 16), (CENTRE_X, 0, GRID_WIDTH, 16)]:
            with self.subTest(side=side):
                tops = [min((y for _, y in find(f, art.PINK, side)), default=None) for f in frames]
                pairs = [(a, b) for a, b in zip(tops, tops[1:]) if a is not None and b is not None]
                self.assertGreater(sum(b < a for a, b in pairs), 2)

    def test_a_heart_is_always_visible(self):
        self.assertTrue(all(find(frame, art.PINK, ABOVE_HEAD) for frame in draw("happy")))


class SadTest(unittest.TestCase):
    # (animation, petal colour, where its flower hangs, where its petal falls)
    CASES = (
        ("thirsty", art.FADED, (24, 2, 36, 11), (34, 11, GRID_WIDTH, GRID_HEIGHT)),
        ("too_wet", art.WHITE, (14, 2, 26, 11), (0, 11, 10, 46)),
    )

    def test_flowers_stay_still(self):
        for name, _, flower, _ in self.CASES:
            with self.subTest(animation=name):
                self.assertEqual(len({tuple(crop(frame, flower)) for frame in draw(name)}), 1)
                sway = FlowerSway(ticks_diff)
                leans = {
                    sway.update(pose.sway_ms, step * 1000) + pose.lean
                    for step, (pose, _) in enumerate(ANIMATIONS[name])
                }
                self.assertEqual(leans, {0})

    def test_petals_fall_to_the_bottom(self):
        for name, colour, _, path in self.CASES:
            with self.subTest(animation=name):
                petals = [find(frame, colour, path) for frame in draw(name)]
                heights = [min(y for _, y in petal) for petal in petals if petal]
                self.assertGreater(len(heights), 4)
                self.assertEqual(heights, sorted(set(heights)))
                self.assertGreater(heights[-1], 40)

    def test_too_wet_alternates_percent_and_warning(self):
        # The warning looks the same whatever the percentage is.
        warnings = [a == b for a, b in zip(draw("too_wet", 70), draw("too_wet", 85))]
        self.assertEqual(set(warnings), {True, False})

    def test_background_daisies_are_duller_when_too_wet(self):
        self.assertTrue(find(draw("too_wet")[0], art.DULL_WHITE))
        self.assertFalse(find(draw("blink")[0], art.DULL_WHITE))
