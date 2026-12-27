"""Made-up readings that step through every mood, for checking the screen without a sensor."""

import mood

# (mood, percent, duration in milliseconds). Content lasts longer, so that several idle
# animations get a turn.
STAGES = [
    (mood.THIRSTY, 8, 8000),
    (mood.CONTENT, 42, 25000),
    (mood.HAPPY, 100, 8000),
    (mood.TOO_WET, 85, 8000),
]
LOOP_MS = sum(stage[2] for stage in STAGES)


def reading_at(elapsed_ms: int) -> tuple:
    """Returns the (mood, percent) to show at this point in the loop."""
    remaining = elapsed_ms % LOOP_MS
    for stage_mood, percent, duration in STAGES:
        if remaining < duration:
            return stage_mood, percent
        remaining -= duration
    raise AssertionError("remaining is always inside a stage")
