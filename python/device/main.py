"""Plant pet. The board runs this file by itself whenever it has power.

Demo only for now: it cycles through every mood using made-up readings, with no sensor.
"""

import random
import time

import demo
from animator import Animator
from board import create_display
from flower import FlowerSway
from render import render

LOOP_DELAY_MS = 20


def main():
    display = create_display()
    animator = Animator(random.choice, time.ticks_diff)
    sway = FlowerSway(time.ticks_diff)
    started = time.ticks_ms()
    shown = None
    while True:
        now = time.ticks_ms()
        mood, percent = demo.reading_at(time.ticks_diff(now, started))
        pose = animator.update(mood, now)
        picture = (pose, percent, sway.update(pose.sway_ms, now))
        if picture != shown:  # Drawing is slow in Python, so skip it when nothing changed.
            display.show(render(*picture))
            shown = picture
        time.sleep_ms(LOOP_DELAY_MS)


if __name__ == "__main__":
    main()
