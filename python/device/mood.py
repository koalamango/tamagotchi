"""Decides how the pet feels from the soil moisture."""

THIRSTY = "thirsty"
CONTENT = "content"
HAPPY = "happy"
TOO_WET = "too_wet"

# Starting values for a succulent. Tune them in the real pot.
THIRSTY_BELOW = 20
WET_FROM = 60
# How far a reading must move back past a limit before the mood changes.
MARGIN = 5
# Must stay under about 6 days, the longest gap MicroPython's ticks_diff() can measure.
TOO_WET_AFTER_MS = 3 * 24 * 60 * 60 * 1000


class MoodTracker:
    """Turns moisture into a mood, without flickering between two moods at a limit."""

    def __init__(self, ticks_diff):
        """ticks_diff(later, earlier) returns the milliseconds between two clock readings."""
        self._ticks_diff = ticks_diff
        self._mood = CONTENT
        self._wet_since = 0

    def update(self, percent: float, now: int) -> str:
        """Returns the mood for this reading. now comes from the millisecond clock."""
        if self._is_wet(percent):
            self._mood = self._wet_mood(now)
        elif self._is_thirsty(percent):
            self._mood = THIRSTY
        else:
            self._mood = CONTENT
        return self._mood

    def _wet_mood(self, now):
        if self._mood == TOO_WET:
            return TOO_WET  # Stays until the soil dries, so a clock wrap cannot undo it.
        if self._mood != HAPPY:
            self._wet_since = now
        soaked_ms = self._ticks_diff(now, self._wet_since)
        return TOO_WET if soaked_ms >= TOO_WET_AFTER_MS else HAPPY

    def _is_wet(self, percent):
        was_wet = self._mood in (HAPPY, TOO_WET)
        return percent >= WET_FROM - (MARGIN if was_wet else 0)

    def _is_thirsty(self, percent):
        return percent < THIRSTY_BELOW + (MARGIN if self._mood == THIRSTY else 0)
