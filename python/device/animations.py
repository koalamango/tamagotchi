"""Every animation, as a list of (pose, duration in milliseconds) steps."""

from pose import Pose


def _asleep(step):
    # The eyes rise and fall with each breath.
    eyes = "asleep_low" if step % 2 else "asleep"
    return Pose(eyes=eyes, effect="snore", effect_step=step, sway_ms=700)


def _thirsty(step, eyes="watery"):
    return Pose(
        eyes=eyes, flower="wilted", scene="dry", effect="drought", effect_step=step, sway_ms=0
    )


def _happy(step, shift, lean):
    # The flower trails behind the pet, so it has no sway of its own.
    return Pose(
        eyes="smiling", effect="hearts", effect_step=step, shift=shift, sway_ms=0, lean=lean
    )


def _too_wet(step, eyes, warning=""):
    return Pose(
        eyes=eyes,
        flower="soggy",
        scene="soaked",
        effect="flood",
        effect_step=step,
        warning=warning,
        sway_ms=0,
    )


_OPEN = Pose()
_CLOSED = Pose(eyes="closed")
_EARS_FOLDED = Pose(ears="folded")

ANIMATIONS = {
    "blink": [(_OPEN, 2000), (_CLOSED, 130), (_OPEN, 250), (_CLOSED, 130), (_OPEN, 1000)],
    "look_around": [
        (Pose(eyes="look_ahead"), 900),
        (Pose(eyes="look_left"), 900),
        (Pose(eyes="look_ahead"), 300),
        (Pose(eyes="look_right"), 900),
        (_CLOSED, 130),
        (Pose(eyes="look_ahead"), 700),
    ],
    "ear_twitch": [
        (_OPEN, 1200),
        (_EARS_FOLDED, 120),
        (_OPEN, 120),
        (_EARS_FOLDED, 120),
        (_OPEN, 1200),
    ],
    "sleep": [(_asleep(step), 900) for step in (0, 1, 2, 3, 2, 3)],
    "thirsty": [(_thirsty(step), 350) for step in range(8)]
    + [(_thirsty(8, eyes="closed"), 200)]
    + [(_thirsty(step), 350) for step in range(9, 12)],
    "happy": [
        (_happy(0, 0, 0), 250),
        (_happy(1, 1, -1), 250),
        (_happy(2, 1, -2), 250),
        (_happy(3, 0, -1), 250),
        (_happy(4, 0, 0), 250),
        (_happy(5, -1, 1), 250),
        (_happy(6, -1, 2), 250),
        (_happy(7, 0, 1), 250),
    ],
    "too_wet": [(_too_wet(step, "squeezed"), 400) for step in range(4)]
    + [(_too_wet(step, "watery", "TOO WET"), 400) for step in range(4, 8)],
}
