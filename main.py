#!/usr/bin/env python3
"""Entry point: copy the artwork into the make.fun output directory."""

import os
import shutil
import sys

ENTRY_FILENAME = "entry.png"


def main() -> int:
    script_dir = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(script_dir, ENTRY_FILENAME)

    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not output_dir:
        print("MAKEFUN_OUTPUT_DIR is not set", file=sys.stderr)
        return 1

    os.makedirs(output_dir, exist_ok=True)
    destination = os.path.join(output_dir, ENTRY_FILENAME)
    shutil.copyfile(source, destination)
    return 0


if __name__ == "__main__":
    sys.exit(main())
