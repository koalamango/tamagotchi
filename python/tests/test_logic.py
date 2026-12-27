"""Tests for moisture, mood, animation choice and the demo."""

import random
import unittest

import demo
import mood
from animations import ANIMATIONS
from animator import ANIMATIONS_FOR_MOOD, Animator
from fakes import TICKS_PERIOD, ticks_diff
from flower import FlowerSway
from moisture import Calibration, MoistureFilter, to_percent
from mood import MoodTracker

CALIBRATION = Calibration(dry_raw=2800, wet_raw=1200)
DAY_MS = 24 * 60 * 60 * 1000


class MoistureTest(unittest.TestCase):
    def test_percent_is_reversed_and_clamped(self):
        for raw, expected in [(2800, 0), (2000, 50), (1200, 100), (4095, 0), (0, 100)]:
            with self.subTest(raw=raw):
                self.assertAlmostEqual(to_percent(raw, CALIBRATION), expected)

    def test_impossible_calibration_is_rejected(self):
        for dry_raw, wet_raw in [(1200, 2800), (2000, 2000), (2000, -1)]:
            with self.subTest(dry_raw=dry_raw, wet_raw=wet_raw), self.assertRaises(ValueError):
                Calibration(dry_raw, wet_raw)

    def test_filter_starts_at_first_reading_and_damps_spikes(self):
        moisture = MoistureFilter(CALIBRATION)
        self.assertAlmostEqual(moisture.update(2000), 50)
        self.assertTrue(50 < moisture.update(1200) < 60)
        for _ in range(200):
            settled = moisture.update(1200)
        self.assertGreater(settled, 99)


class MoodTest(unittest.TestCase):
    def setUp(self):
        self.tracker = MoodTracker(ticks_diff)

    def test_does_not_flicker_at_limits(self):
        steps = [
            (19, mood.THIRSTY),
            (22, mood.THIRSTY),
            (25, mood.CONTENT),
            (22, mood.CONTENT),
            (60, mood.HAPPY),
            (57, mood.HAPPY),
            (54, mood.CONTENT),
        ]
        for now, (percent, expected) in enumerate(steps):
            with self.subTest(step=now, percent=percent):
                self.assertEqual(self.tracker.update(percent, now), expected)

    def test_too_wet_after_three_days_until_soil_dries(self):
        self.tracker.update(80, 0)
        self.assertEqual(self.tracker.update(80, 3 * DAY_MS - 1), mood.HAPPY)
        self.assertEqual(self.tracker.update(80, 3 * DAY_MS), mood.TOO_WET)
        self.assertEqual(self.tracker.update(40, 3 * DAY_MS + 1), mood.CONTENT)
        self.assertEqual(self.tracker.update(80, 3 * DAY_MS + 2), mood.HAPPY)

    def test_wet_timer_survives_clock_wrap(self):
        start = TICKS_PERIOD - DAY_MS
        self.tracker.update(80, start)
        for days, expected in [(2, mood.HAPPY), (3, mood.TOO_WET), (9, mood.TOO_WET)]:
            now = (start + days * DAY_MS) % TICKS_PERIOD
            with self.subTest(days=days):
                self.assertEqual(self.tracker.update(80, now), expected)


class AnimatorTest(unittest.TestCase):
    def setUp(self):
        self.animator = Animator(random.Random(42).choice, ticks_diff)

    def test_advances_when_a_step_ends(self):
        steps = ANIMATIONS["thirsty"]
        duration = steps[0][1]
        self.assertIs(self.animator.update(mood.THIRSTY, 0), steps[0][0])
        self.assertIs(self.animator.update(mood.THIRSTY, duration - 1), steps[0][0])
        self.assertIs(self.animator.update(mood.THIRSTY, duration), steps[1][0])

    def test_mood_change_interrupts_the_animation(self):
        self.animator.update(mood.CONTENT, 0)
        self.animator.update(mood.TOO_WET, 1)
        self.assertEqual(self.animator.current, "too_wet")

    def test_idle_animations_vary_without_repeating(self):
        played = []
        rng = random.Random(42)

        def choose(names):
            played.append(rng.choice(names))
            return played[-1]

        animator = Animator(choose, ticks_diff)
        for now in range(0, 120_000, 50):
            animator.update(mood.CONTENT, now)
        self.assertEqual(set(played), set(ANIMATIONS_FOR_MOOD[mood.CONTENT]))
        self.assertTrue(all(a != b for a, b in zip(played, played[1:])))


class FlowerSwayTest(unittest.TestCase):
    def setUp(self):
        self.sway = FlowerSway(ticks_diff)

    def test_leans_both_ways_in_small_steps(self):
        leans = [self.sway.update(400, now) for now in range(0, 10_000, 20)]
        self.assertGreater(max(leans), 0)
        self.assertLess(min(leans), 0)
        self.assertTrue(all(abs(a - b) <= 1 for a, b in zip(leans, leans[1:])))

    def test_changing_speed_does_not_make_it_jump(self):
        before = [self.sway.update(400, now) for now in range(0, 900, 20)][-1]
        self.assertEqual(self.sway.update(700, 900), before)

    def test_stays_upright_when_still(self):
        self.sway.update(400, 0)
        self.sway.update(400, 400)
        self.assertEqual({self.sway.update(0, now) for now in range(500, 5000, 20)}, {0})

    def test_keeps_moving_when_the_clock_wraps(self):
        start = TICKS_PERIOD - 1000
        times = [(start + ms) % TICKS_PERIOD for ms in range(0, 4000, 20)]
        self.sway.update(0, start)
        self.assertGreater(len({self.sway.update(400, now) for now in times}), 3)


class DemoTest(unittest.TestCase):
    def test_shows_every_mood_and_loops(self):
        seen = {demo.reading_at(now)[0] for now in range(0, demo.LOOP_MS, 1000)}
        self.assertEqual(seen, set(ANIMATIONS_FOR_MOOD))
        self.assertEqual(demo.reading_at(demo.LOOP_MS), demo.reading_at(0))
