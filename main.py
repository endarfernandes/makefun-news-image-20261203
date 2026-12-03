#!/usr/bin/env python3
"""news-image-20261203 entry program.

Writes the finished front page to /output/entry.png.

The image itself is drawn by tools/build_image.py (run once, in the
build session, with Pillow): a legibility-first newspaper front page
summing up Thursday 3 December 2026 in 37 verified stories, with all
lettering rendered by code. This program only copies that finished
image into place, so it needs nothing but the Python standard library,
uses no network, and produces byte-identical output on every run.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSET = os.path.join(HERE, "assets", "entry.png")


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    with open(ASSET, "rb") as src:
        data = src.read()
    # Write in one go so the output is exactly the asset's bytes.
    with open(dest, "wb") as out:
        out.write(data)
    print("wrote %s (%d bytes)" % (dest, len(data)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
