"""Chooses which animation to play and which step of it to show."""

import mood
from animations import ANIMATIONS
from pose import Pose

# One animation is picked at random from the list for the current mood.
ANIMATIONS_FOR_MOOD = {
    mood.THIRSTY: ["thirsty"],
    mood.CONTENT: ["blink", "look_around", "ear_twitch", "sleep"],
    mood.HAPPY: ["happy"],
    mood.TOO_WET: ["too_wet"],
}


class Animator:
    """Plays the animations for the current mood."""

    def __init__(self, choose, ticks_diff):
        """choose(items) picks one item from a list, like random.choice."""
        self._choose = choose
        self._ticks_diff = ticks_diff
        self._mood = None
        self._step = 0
        self._step_started = 0
        self.current = ""

    def update(self, new_mood: str, now: int) -> Pose:
        """Returns the pose to show now. A mood change takes effect straight away."""
        if new_mood != self._mood:
            self._mood = new_mood
            self._start_next(now)
        elif self._ticks_diff(now, self._step_started) >= self._steps()[self._step][1]:
            self._advance(now)
        return self._steps()[self._step][0]

    def _steps(self):
        return ANIMATIONS[self.current]

    def _advance(self, now):
        if self._step + 1 == len(self._steps()):
            self._start_next(now)
            return
        self._step += 1
        self._step_started = now

    def _start_next(self, now):
        names = ANIMATIONS_FOR_MOOD[self._mood]
        # Avoid playing the same animation twice in a row when there is another choice.
        others = [name for name in names if name != self.current]
        self.current = self._choose(others or names)
        self._step = 0
        self._step_started = now
