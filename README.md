# Tamagotchi plant pet

|                                                Thirsty                                                 |                               Happy                               |                                        Too wet                                         |
| :----------------------------------------------------------------------------------------------------: | :---------------------------------------------------------------: | :------------------------------------------------------------------------------------: |
| ![A black pixel-art cat with watery eyes under a wilted flower that drops a petal](images/thirsty.gif) | ![The cat swaying happily with floating hearts](images/happy.gif) | ![The cat sitting in a puddle in the rain under a drooping flower](images/too_wet.gif) |

A pixel-art cat that lives on a small screen and shows how a plant is feeling. It is written in MicroPython for the Waveshare ESP32-S3-LCD-1.69.

## Moods

| Mood    | Soil moisture          | What the cat does                                                   |
| ------- | ---------------------- | ------------------------------------------------------------------- |
| Thirsty | Below 20%              | Watery eyes, and a wilted flower that drops petals                  |
| Content | 20% to 59%             | Blinks, looks around, twitches its ears or sleeps, chosen at random |
| Happy   | 60% or more            | Sways from side to side with floating hearts                        |
| Too wet | 60% or more for 3 days | Sits in a puddle in the rain, with a drooping flower                |

The limits are starting values for a succulent. They are at the top of `python/device/mood.py`. To stop the cat flickering between moods, thirsty lasts until the soil reaches 25%, and the wet moods last until it drops below 55%. The 3-day count restarts if the board loses power.

The mood rules are written and tested, but the board currently runs a demo that steps through all four moods every 49 seconds.

## Hardware

- Waveshare ESP32-S3-LCD-1.69 (240 x 280 pixels, ST7789V2 display driver, no touch)
- A USB-C cable that carries data
- A capacitive soil moisture sensor

## Set up the board

You need Python 3 on your computer. These commands are for macOS or Linux, and are run from the project folder.

1. Install the tools:

   ```
   python3 -m venv .venv
   source .venv/bin/activate
   pip install esptool mpremote
   ```

2. Plug in the board. Back up what is on it, because the next step erases it:

   ```
   mkdir -p build
   esptool read-flash 0 ALL build/original_backup.bin
   ```

3. Download the ESP32-S3 firmware from [micropython.org](https://micropython.org/download/ESP32_GENERIC_S3/) and save it as `build/micropython.bin`. This project was tested with version 1.29.0. Then install it:

   ```
   esptool erase-flash
   esptool write-flash 0 build/micropython.bin
   ```

4. Unplug the board and plug it back in.

## Run the cat

```
mpremote cp python/device/*.py :
mpremote reset
```

The cat then starts by itself whenever the board has power.

## Work on it without the board

```
python3 python/run_tests.py
python3 python/tools/preview.py
```

The first command runs the tests. The second draws every animation as a GIF in `python/build/preview`. Neither needs anything installed apart from Python.

## Project structure

```text
images/                     Pictures used in this README
python/
├── run_tests.py            Runs all the tests
├── device/                 Files that are copied to the board
│   ├── main.py             Starts the cat when the board has power
│   ├── board.py            Pin numbers and screen connection
│   ├── display.py          Screen driver
│   ├── render.py           Draws the cat onto a small grid
│   ├── art.py              All the drawings and colours
│   ├── pose.py             Describes one picture of the cat
│   ├── animations.py       Steps and timing of each animation
│   ├── animator.py         Chooses which animation to play
│   ├── flower.py           Sways the flower
│   ├── mood.py             Turns moisture into a mood
│   ├── moisture.py         Turns sensor readings into a percentage
│   └── demo.py             Made-up readings for the demo
├── tests/
│   ├── fakes.py            Pretend screen, pins and clock
│   ├── test_animations.py
│   ├── test_logic.py
│   └── test_picture.py
└── tools/
    ├── preview.py          Draws the animations as GIFs
    └── gif_writer.py       Writes the GIF files
```

## Troubleshooting

| Problem                                | Try this                                                   |
| -------------------------------------- | ---------------------------------------------------------- |
| The board is not found                 | Use another USB cable, as some only charge                 |
| `could not enter raw repl`             | Unplug the board, wait 10 seconds and plug it back in      |
| `esptool` cannot connect               | Unplug the board, then hold BOOT while plugging it back in |
| `no matches found: python/device/*.py` | Run the command from the project folder                    |
