#!/usr/bin/env python3
"""NI28 v4 entrypoint (written fresh for v4, stdlib only).

Copies the bundled entry.png to the grader's output directory.
Validates the PNG header (signature, 1024x1024, 8-bit RGB) before
copying. Writes only inside MAKEFUN_OUTPUT_DIR (or the current
directory when it is unset). Skips the copy when source and target
are the same file.
"""
import os
import shutil
import struct
import sys

NAME = "entry.png"
EXPECTED_W = 1024
EXPECTED_H = 1024


def main():
    here = os.path.dirname(os.path.realpath(__file__))
    src = os.path.join(here, NAME)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.getcwd()
    out_dir = os.path.realpath(out_dir)
    dst = os.path.join(out_dir, NAME)

    with open(src, "rb") as fh:
        head = fh.read(33)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        sys.exit("not a PNG: %s" % src)
    width, height, depth, ctype = struct.unpack(">IIBB", head[16:26])
    if (width, height) != (EXPECTED_W, EXPECTED_H):
        sys.exit("bad size %dx%d" % (width, height))
    if depth != 8 or ctype != 2:
        sys.exit("not 8-bit RGB (depth %d, type %d)" % (depth, ctype))
    size = os.path.getsize(src)
    if size > 1048576:
        sys.exit("too large: %d bytes (max 1 MiB)" % size)

    if os.path.realpath(src) == os.path.realpath(dst):
        print("already in place: %s" % dst)
        return 0
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(src, dst)
    print("wrote %s" % dst)
    return 0


if __name__ == "__main__":
    sys.exit(main())
