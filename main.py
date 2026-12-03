#!/usr/bin/env python3
"""Publish the bundled front-page artwork to the harness output directory.

The artwork itself ships in this repository as ``entry.png`` (it is drawn by
``compose.py``).  Running this module copies that file, unchanged, into the
output folder the harness points at: ``$MAKEFUN_OUTPUT_DIR`` when set, else
``/output``.  The copy is byte-for-byte; nothing is re-encoded.
"""

import os
import shutil
import sys
from pathlib import Path

ARTWORK_FILENAME = "entry.png"
DEFAULT_OUTPUT_FOLDER = "/output"
ENV_POINTER = "MAKEFUN_OUTPUT_DIR"


def artwork_source() -> Path:
    """Locate the committed artwork next to this module."""
    return Path(__file__).resolve().parent / ARTWORK_FILENAME


def destination_folder() -> Path:
    """Resolve (and create) the folder the harness wants the artwork in."""
    pointed = os.environ.get(ENV_POINTER, "").strip()
    folder = Path(pointed) if pointed else Path(DEFAULT_OUTPUT_FOLDER)
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def publish() -> Path:
    """Copy the artwork into the output folder and return the target path."""
    source = artwork_source()
    if not source.is_file():
        raise FileNotFoundError(f"artwork missing from repository: {source}")
    target = destination_folder() / ARTWORK_FILENAME
    shutil.copyfile(source, target)
    return target


def main() -> int:
    target = publish()
    print(f"published {target} ({target.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
