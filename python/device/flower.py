"""Sways the flower on its own timer, so that it keeps moving while the face changes."""

# How far the flower leans at each step, in grid cells. Negative is left.
LEAN_PATTERN = (0, 1, 2, 1, 0, -1, -2, -1)


class FlowerSway:
    """Tracks how far the flower is leaning."""

    def __init__(self, ticks_diff):
        """ticks_diff(later, earlier) returns the milliseconds between two clock readings."""
        self._ticks_diff = ticks_diff
        self._position = 0
        self._moved_at = 0

    def update(self, step_ms: int, now: int) -> int:
        """Returns the lean to draw now. step_ms is the time between steps, or 0 to stay still."""
        if step_ms == 0:
            self._position = 0
            self._moved_at = now
        elif self._ticks_diff(now, self._moved_at) >= step_ms:
            self._position = (self._position + 1) % len(LEAN_PATTERN)
            self._moved_at = now
        return LEAN_PATTERN[self._position]
