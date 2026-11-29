#!/usr/bin/env python3
"""Entry point: python3 comp.py <command> <engagement folder> [options]. See `python3 comp.py -h`."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from compkit.cli import main  # noqa: E402

if __name__ == "__main__":
    main()
