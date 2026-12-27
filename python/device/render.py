"""Draws the pet onto a small grid of colour numbers."""

import art

# Each grid cell is 5 x 5 pixels on the 240 x 280 screen. The pet is drawn in chunky 2 x 2
# cell blocks, and the text in single cells so that it stays small.
GRID_WIDTH = 48
GRID_HEIGHT = 56
CELL_PIXELS = 5
ART_SCALE = 2
CELL_SCALE = 1

# Pet and scenery positions are in blocks, text positions in cells.
PET_X = 3
PET_Y = 8
LEFT_EYE_X = 2
RIGHT_EYE_X = 11
EYE_Y = 6
STEM_X = 9
# The flower is drawn in cells. FLOWER_TOP is measured from the top of the cat's head.
FLOWER_TOP = -14
FLOWER_OFFSET_X = -4  # From the stem to the left edge.
STEM_HEIGHT = 6  # Above the head. This is the part that bends.
STEM_ROOT = 4
WATER_Y = 23  # Just below the chin.
WAVE_LENGTH = 4
RAIN_FALL_PER_STEP = 2
RAIN_STEPS = 4
TEAR_STEPS = 4
HEART_Y = 10  # In cells, just above the ears.
HEART_RISE_PER_STEP = 2
HEART_VISIBLE_STEPS = 6
HEART_CYCLE_STEPS = 8
TEXT_Y = 50
GLYPH_WIDTH = 3


def render(pose, percent: float, lean: int = 0) -> bytearray:
    """Returns the grid, row by row, as positions in art.PALETTE.

    Percent is clamped to 0-100. Lean is how many cells the flower tilts, negative for left.
    """
    frame = bytearray(GRID_WIDTH * GRID_HEIGHT)
    pet_x = PET_X + pose.shift
    _draw_scene(frame, art.SCENES[pose.scene])
    _draw_pet(frame, pose, pet_x)
    _draw_flower(frame, pose.flower, pet_x, lean + pose.lean)
    _draw_effect(frame, pose.effect, pose.effect_step)
    _draw_text(frame, pose.warning or f"{max(0, min(100, int(percent)))}%")
    return frame


def _fill(frame, x, y, width, height, colour, scale=ART_SCALE):
    """Fills a rectangle. Anything outside the grid is ignored, so art can overlap the edge."""
    left = max(0, x * scale)
    right = min(GRID_WIDTH, (x + width) * scale)
    if left >= right:
        return
    cells = bytes([colour]) * (right - left)
    for row in range(max(0, y * scale), min(GRID_HEIGHT, (y + height) * scale)):
        start = row * GRID_WIDTH
        frame[start + left : start + right] = cells


def _draw(frame, x, y, rows, scale=ART_SCALE):
    """Draws rows of symbols. A '.' is see-through."""
    for row_number, row in enumerate(rows):
        for column, symbol in enumerate(row):
            if symbol != ".":
                _fill(frame, x + column, y + row_number, 1, 1, art.SYMBOLS[symbol], scale)


def _draw_scene(frame, scene):
    ground, tuft, daisy = scene
    _fill(frame, 0, 0, GRID_WIDTH, GRID_HEIGHT, ground)
    for x, y in art.TUFT_POSITIONS:
        _fill(frame, x, y, 1, 1, tuft)
    for x, y in art.DAISY_POSITIONS:
        _draw(frame, x, y, daisy)


def _draw_pet(frame, pose, pet_x):
    _draw(frame, pet_x, PET_Y, art.BODY)
    left_ear, right_ear = art.EARS[pose.ears]
    _draw(frame, pet_x, PET_Y, left_ear)
    _draw(frame, pet_x + 14, PET_Y, right_ear)
    _draw_eyes(frame, pose.eyes, pet_x)
    _draw(frame, pet_x + 9, PET_Y + 11, art.NOSE)


def _draw_eyes(frame, eyes, pet_x):
    y = PET_Y + EYE_Y
    for eye_x, rows in zip((pet_x + LEFT_EYE_X, pet_x + RIGHT_EYE_X), art.EYES[eyes]):
        _draw(frame, eye_x, y, rows)
        if eyes in art.EYE_SHINE_POSITIONS:
            shine_x, shine_y = art.EYE_SHINE_POSITIONS[eyes]
            x = eye_x * ART_SCALE + shine_x
            _draw(frame, x, y * ART_SCALE + shine_y, art.EYE_SHINE, CELL_SCALE)


def _draw_flower(frame, flower, pet_x, lean):
    stem_x = (pet_x + STEM_X) * ART_SCALE
    head_y = PET_Y * ART_SCALE
    if flower in art.DROOPING_FLOWERS:
        offset_x, rows = art.DROOPING_FLOWERS[flower]
        _draw(frame, stem_x + offset_x, head_y + FLOWER_TOP, rows, CELL_SCALE)
        return
    _fill(frame, stem_x, head_y, ART_SCALE, STEM_ROOT, art.STEM, CELL_SCALE)
    for height in range(STEM_HEIGHT):
        x = stem_x + _stem_bend(lean, height)
        _fill(frame, x, head_y - 1 - height, ART_SCALE, 1, art.STEM, CELL_SCALE)
    x = stem_x + FLOWER_OFFSET_X + lean
    _draw(frame, x, head_y + FLOWER_TOP, art.FLOWER, CELL_SCALE)


def _stem_bend(lean, height):
    """Splits the bend into equal steps, so that the stem slants evenly and meets the flower."""
    steps = height * (abs(lean) + 1) // STEM_HEIGHT
    return steps if lean > 0 else -steps


def _draw_effect(frame, effect, step):
    if effect == "drought":
        _draw_drought(frame, step)
    elif effect == "snore":
        for x, y in art.SNORE_POSITIONS[step]:
            _draw(frame, x, y, art.SNORE, CELL_SCALE)
    elif effect == "hearts":
        _draw_hearts(frame, step)
    elif effect == "flood":
        _draw_flood(frame, step)


def _draw_hearts(frame, step):
    for x, head_start in art.HEART_STARTS:
        age = (step + head_start) % HEART_CYCLE_STEPS
        if age < HEART_VISIBLE_STEPS:
            wobble = age % 2
            _draw(frame, x + wobble, HEART_Y - age * HEART_RISE_PER_STEP, art.HEART, CELL_SCALE)


def _draw_drought(frame, step):
    tear_step = step % TEAR_STEPS
    if tear_step > 0:
        _draw(frame, PET_X + LEFT_EYE_X, PET_Y + EYE_Y + 3 + tear_step, art.DROP)
    _draw_petal(frame, art.DRY_PETAL, art.DRY_PETAL_PATH[step])


def _draw_flood(frame, step):
    for x, y in art.RAIN_POSITIONS:
        _draw(frame, x, y + step % RAIN_STEPS * RAIN_FALL_PER_STEP, art.DROP)
    _draw_petal(frame, art.WET_PETAL, art.WET_PETAL_PATH[step])
    _draw_puddle(frame, step)


def _draw_petal(frame, petal, position):
    if position:
        _draw(frame, *position, petal, CELL_SCALE)


def _draw_puddle(frame, step):
    _fill(frame, 0, WATER_Y, GRID_WIDTH, GRID_HEIGHT, art.WATER)
    for x in range(GRID_WIDTH // ART_SCALE):
        if (x + step) % WAVE_LENGTH < WAVE_LENGTH // 2:
            _fill(frame, x, WATER_Y, 1, 1, art.WHITE)


def _draw_text(frame, text):
    """Draws centred text. Only the characters in art.GLYPHS are available."""
    spacing = GLYPH_WIDTH + 1
    x = (GRID_WIDTH - (len(text) * spacing - 1)) // 2
    for character in text:
        _draw(frame, x, TEXT_Y, art.GLYPHS[character], CELL_SCALE)
        x += spacing
