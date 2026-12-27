"""Driver for the ST7789V2 screen on the Waveshare ESP32-S3-LCD-1.69."""

import art
from render import CELL_PIXELS, GRID_HEIGHT, GRID_WIDTH

# The controller has 320 rows of memory. The 280 visible ones start at row 20.
ROW_OFFSET = 20

RESET_MS = 120
WAKE_MS = 120

SOFTWARE_RESET = 0x01
WAKE_UP = 0x11
INVERT_ON = 0x21  # This type of panel shows negative colours without it.
SCREEN_ON = 0x29
SET_COLUMNS = 0x2A
SET_ROWS = 0x2B
WRITE_PIXELS = 0x2C
SET_ORIENTATION = 0x36
SET_COLOUR_FORMAT = 0x3A
COLOUR_16_BIT = 0x55


def to_rgb565(rgb: int) -> bytes:
    """Converts 0xRRGGBB to the two bytes the screen expects."""
    value = (rgb >> 8 & 0xF800) | (rgb >> 5 & 0x07E0) | (rgb >> 3 & 0x001F)
    return bytes([value >> 8, value & 0xFF])


class Display:
    """Shows frames from render(). The bus and pins are passed in, so tests can use fakes."""

    def __init__(self, spi, dc, cs, reset, backlight, sleep_ms):
        self._spi = spi
        self._dc = dc  # Low for a command, high for data.
        self._cs = cs
        self._reset = reset
        self._backlight = backlight
        self._sleep_ms = sleep_ms
        self._shown = None
        self._cells = [to_rgb565(rgb) * CELL_PIXELS for rgb in art.PALETTE]

    def begin(self) -> None:
        """Starts the screen. The backlight stays off until the first frame is drawn."""
        self._backlight.value(0)
        self._cs.value(1)
        for level in (1, 0, 1):
            self._reset.value(level)
            self._sleep_ms(RESET_MS)
        self._send(SOFTWARE_RESET)
        self._sleep_ms(RESET_MS)
        self._send(WAKE_UP)
        self._sleep_ms(WAKE_MS)
        self._send(SET_COLOUR_FORMAT, bytes([COLOUR_16_BIT]))
        self._send(SET_ORIENTATION, bytes([0]))
        self._send(INVERT_ON)
        self._send(SCREEN_ON)
        self._shown = None

    def show(self, frame: bytearray) -> None:
        """Draws a frame, sending only the rows that changed so that it does not flicker."""
        for y in range(GRID_HEIGHT):
            start = y * GRID_WIDTH
            row = frame[start : start + GRID_WIDTH]
            if self._shown is None or row != self._shown[start : start + GRID_WIDTH]:
                self._send_row(y, row)
        self._shown = frame
        self._backlight.value(1)

    def _send_row(self, y, row):
        top = y * CELL_PIXELS + ROW_OFFSET
        self._send(SET_COLUMNS, _span(0, GRID_WIDTH * CELL_PIXELS - 1))
        self._send(SET_ROWS, _span(top, top + CELL_PIXELS - 1))
        line = b"".join([self._cells[colour] for colour in row])
        self._send(WRITE_PIXELS, line * CELL_PIXELS)

    def _send(self, command, data=b""):
        self._cs.value(0)
        self._dc.value(0)
        self._spi.write(bytes([command]))
        if data:
            self._dc.value(1)
            self._spi.write(data)
        self._cs.value(1)


def _span(first, last):
    return bytes([first >> 8, first & 0xFF, last >> 8, last & 0xFF])
