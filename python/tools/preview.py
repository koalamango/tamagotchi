"""Draws every animation as a GIF, plus one sheet of all the frames, in python/build/preview."""

import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "device"))

import art  # noqa: E402
from animations import ANIMATIONS  # noqa: E402
from flower import FlowerSway  # noqa: E402
from gif_writer import write_gif  # noqa: E402
from render import CELL_PIXELS, GRID_HEIGHT, GRID_WIDTH, render  # noqa: E402

OUTPUT = ROOT / "build" / "preview"
WIDTH = GRID_WIDTH * CELL_PIXELS
HEIGHT = GRID_HEIGHT * CELL_PIXELS
CORNER_RADIUS = 40  # Estimated from the photo of the real screen.
SHEET_SCALE = 2  # The sheet shows frames at half size.
SHEET_GAP = 8
TICK_MS = 10
MIN_PREVIEW_MS = 6000  # Short animations repeat, so that the flower has time to sway.
BEZEL = len(art.PALETTE)
PALETTE = art.PALETTE + [0x000000]

# (animation, percentage to show), in the order used on the sheet.
PREVIEWS = [
    ("thirsty", 8),
    ("blink", 42),
    ("look_around", 42),
    ("ear_twitch", 42),
    ("sleep", 42),
    ("happy", 100),
    ("too_wet", 85),
]


def is_under_bezel(x, y):
    dx = max(CORNER_RADIUS - x, x - (WIDTH - 1 - CORNER_RADIUS), 0)
    dy = max(CORNER_RADIUS - y, y - (HEIGHT - 1 - CORNER_RADIUS), 0)
    return dx * dx + dy * dy > CORNER_RADIUS * CORNER_RADIUS


BEZEL_POSITIONS = [
    y * WIDTH + x for y in range(HEIGHT) for x in range(WIDTH) if is_under_bezel(x, y)
]


def to_pixels(frame):
    pixels = bytearray()
    for start in range(0, len(frame), GRID_WIDTH):
        row = frame[start : start + GRID_WIDTH]
        pixels += b"".join(bytes([colour]) * CELL_PIXELS for colour in row) * CELL_PIXELS
    for position in BEZEL_POSITIONS:
        pixels[position] = BEZEL
    return pixels


def play(steps, percent):
    """Plays an animation with the flower swaying, as (pixels, milliseconds) frames."""
    sway = FlowerSway(lambda later, earlier: later - earlier)
    repeats = -(-MIN_PREVIEW_MS // sum(ms for _, ms in steps))
    pictures = []  # Each entry is [pose, lean, milliseconds].
    now = 0
    for pose, duration in steps * repeats:
        for _ in range(0, duration, TICK_MS):
            lean = sway.update(pose.sway_ms, now)
            if pictures and pictures[-1][:2] == [pose, lean]:
                pictures[-1][2] += TICK_MS
            else:
                pictures.append([pose, lean, TICK_MS])
            now += TICK_MS
    return [(to_pixels(render(pose, percent, lean)), ms) for pose, lean, ms in pictures]


def write_sheet(animations):
    """One animation per row, one step per column, with the flower upright."""
    tile_width = WIDTH // SHEET_SCALE + SHEET_GAP
    tile_height = HEIGHT // SHEET_SCALE + SHEET_GAP
    sheet_width = max(len(frames) for frames in animations) * tile_width
    sheet_height = len(animations) * tile_height
    sheet = bytearray([BEZEL]) * (sheet_width * sheet_height)
    for row, frames in enumerate(animations):
        for column, pixels in enumerate(frames):
            for y in range(HEIGHT // SHEET_SCALE):
                source = y * SHEET_SCALE * WIDTH
                line = pixels[source : source + WIDTH : SHEET_SCALE]
                target = (row * tile_height + y) * sheet_width + column * tile_width
                sheet[target : target + len(line)] = line
    write_gif(OUTPUT / "all_frames.gif", sheet_width, sheet_height, PALETTE, [(sheet, 0)])


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    animations = []
    for name, percent in PREVIEWS:
        steps = ANIMATIONS[name]
        write_gif(OUTPUT / f"{name}.gif", WIDTH, HEIGHT, PALETTE, play(steps, percent))
        animations.append([to_pixels(render(pose, percent)) for pose, _ in steps])
    write_sheet(animations)
    print(f"Previews written to {OUTPUT}")


if __name__ == "__main__":
    main()
