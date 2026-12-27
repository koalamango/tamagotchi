"""Stand-ins for the board's hardware and clock."""

TICKS_PERIOD = 1 << 30


def ticks_diff(later, earlier):
    """Behaves like MicroPython's time.ticks_diff(), including the wrap-around."""
    half = TICKS_PERIOD // 2
    return (later - earlier + half) % TICKS_PERIOD - half


class FakePin:
    def __init__(self):
        self.level = None

    def value(self, level):
        self.level = level


class FakeScreen:
    """Acts as the SPI bus, and decodes the commands into pixels as the real screen would."""

    MEMORY_ROWS = 320
    COLUMNS = 240

    def __init__(self, dc, cs):
        self.dc = dc
        self.cs = cs
        self.memory = [[None] * self.COLUMNS for _ in range(self.MEMORY_ROWS)]
        self.commands = []
        self._columns = self._rows = (0, 0)

    def write(self, data):
        assert self.cs.level == 0, "wrote while the screen was not selected"
        if self.dc.level == 0:
            self.commands.extend(data)
        elif self.commands[-1] == 0x2A:
            self._columns = self._span(data)
        elif self.commands[-1] == 0x2B:
            self._rows = self._span(data)
        elif self.commands[-1] == 0x2C:
            self._store(data)

    @staticmethod
    def _span(data):
        return data[0] << 8 | data[1], data[2] << 8 | data[3]

    def _store(self, data):
        first_column, last_column = self._columns
        width = last_column - first_column + 1
        assert len(data) == width * (self._rows[1] - self._rows[0] + 1) * 2
        for i in range(0, len(data), 2):
            row, column = divmod(i // 2, width)
            self.memory[self._rows[0] + row][first_column + column] = bytes(data[i : i + 2])
