"""Describes one picture of the pet. The names match the drawings in art.py."""


class Pose:
    """Everything needed to draw one frame, apart from the percentage."""

    def __init__(
        self,
        eyes: str = "open",
        ears: str = "up",
        flower: str = "normal",
        scene: str = "lush",
        effect: str = "none",
        effect_step: int = 0,
        shift: int = 0,
        warning: str = "",
        sway_ms: int = 400,
        lean: int = 0,
    ):
        self.eyes = eyes
        self.ears = ears
        self.flower = flower
        self.scene = scene
        self.effect = effect
        self.effect_step = effect_step
        self.shift = shift  # Blocks the pet is moved right by. Negative is left.
        self.warning = warning  # Shown in place of the percentage when set.
        self.sway_ms = sway_ms  # Time between flower movements, or 0 to keep it still.
        self.lean = lean  # Cells the flower tilts by, on top of any sway.
