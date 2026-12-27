"""Turns raw sensor readings into a smoothed moisture percentage."""

# Share of each new reading that reaches the output. Soil changes slowly, so keep it low.
SMOOTHING = 0.1


class Calibration:
    """Raw readings in dry air and in water. This sensor reads higher when drier."""

    def __init__(self, dry_raw: int, wet_raw: int):
        if wet_raw < 0 or dry_raw <= wet_raw:
            raise ValueError("dry_raw must be greater than wet_raw, and neither can be negative")
        self.dry_raw = dry_raw
        self.wet_raw = wet_raw


def to_percent(raw: int, calibration: Calibration) -> float:
    """Converts a raw reading to 0-100, relative to the calibration points."""
    span = calibration.dry_raw - calibration.wet_raw
    percent = 100 * (calibration.dry_raw - raw) / span
    return max(0.0, min(100.0, percent))


class MoistureFilter:
    """Smooths out sensor noise with an exponential moving average."""

    def __init__(self, calibration: Calibration):
        self._calibration = calibration
        self._percent = None

    def update(self, raw: int) -> float:
        """Adds a raw reading and returns the smoothed percentage."""
        percent = to_percent(raw, self._calibration)
        if self._percent is None:
            self._percent = percent
        else:
            self._percent += SMOOTHING * (percent - self._percent)
        return self._percent
