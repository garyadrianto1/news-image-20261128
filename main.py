#!/usr/bin/env python3
"""NI28 entry program (make.fun harness program/v1).

Copies the pre-drawn entry.png (a sibling file in the repository root)
to the output directory and self-checks it. Standard library only:
no PIL, no network, no randomness, no current time.

Output directory: $MAKEFUN_OUTPUT_DIR when set and non-empty, else the
current working directory.
"""
import os
import shutil
import struct
import sys

EXPECTED_W = 1024
EXPECTED_H = 1024
MAX_BYTES = 1024 * 1024


def fail(msg):
    print("error: %s" % msg, file=sys.stderr)
    return 1


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    if not os.path.isfile(src):
        return fail("entry.png not found next to main.py")
    size = os.path.getsize(src)
    if size > MAX_BYTES:
        return fail("entry.png is %d bytes, over the 1 MiB limit" % size)
    with open(src, "rb") as f:
        head = f.read(26)
    if len(head) < 26 or head[:8] != b"\x89PNG\r\n\x1a\n":
        return fail("entry.png is not a PNG file")
    if head[12:16] != b"IHDR":
        return fail("entry.png has no IHDR chunk")
    width, height = struct.unpack(">II", head[16:24])
    bit_depth = head[24]
    colour_type = head[25]
    if (width, height) != (EXPECTED_W, EXPECTED_H):
        return fail("entry.png is %dx%d, expected 1024x1024"
                    % (width, height))
    if bit_depth != 8:
        return fail("entry.png bit depth is %d, expected 8" % bit_depth)
    if colour_type != 2:
        return fail("entry.png colour type is %d, expected 2 (RGB)"
                    % colour_type)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.getcwd()
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    if os.path.realpath(src) != os.path.realpath(dst):
        shutil.copyfile(src, dst)
    print("wrote entry.png (%dx%d, RGB, %d bytes) to %s"
          % (width, height, size, out_dir))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
