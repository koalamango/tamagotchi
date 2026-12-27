"""Pins for the Waveshare ESP32-S3-LCD-1.69. They are the same on V1 and V2 boards."""

import time

from machine import SPI, Pin

from display import Display

PIN_DC = 4
PIN_CS = 5
PIN_CLOCK = 6
PIN_DATA = 7
PIN_RESET = 8
PIN_BACKLIGHT = 15

SPI_BUS = 1
SPI_SPEED_HZ = 40_000_000


def create_display() -> Display:
    """Connects to the built-in screen and starts it."""
    # Polarity and phase 1 (SPI mode 3) match what the Arduino library uses for this screen.
    spi = SPI(
        SPI_BUS,
        baudrate=SPI_SPEED_HZ,
        polarity=1,
        phase=1,
        sck=Pin(PIN_CLOCK),
        mosi=Pin(PIN_DATA),
    )
    display = Display(
        spi,
        dc=Pin(PIN_DC, Pin.OUT),
        cs=Pin(PIN_CS, Pin.OUT, value=1),
        reset=Pin(PIN_RESET, Pin.OUT, value=1),
        backlight=Pin(PIN_BACKLIGHT, Pin.OUT, value=0),
        sleep_ms=time.sleep_ms,
    )
    display.begin()
    return display
