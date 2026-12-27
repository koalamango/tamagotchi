"""Runs the Mac tests: python3 run_tests.py"""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).parent


def main() -> int:
    sys.path.insert(0, str(ROOT / "device"))  # Lets the tests import the board's files.
    suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"))
    result = unittest.TextTestRunner().run(suite)
    return 0 if result.wasSuccessful() and result.testsRun else 1


if __name__ == "__main__":
    sys.exit(main())
