"""Puts the exercise packages (ch06, ch07, ...) on the import path.

By default the tests import your code from this folder.
Run with SOLUTIONS=1 to import the reference solutions instead:

    SOLUTIONS=1 pytest tests/ch06
"""

import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "solutions" / "python" if os.environ.get("SOLUTIONS") else HERE

sys.path.insert(0, str(SOURCE))
