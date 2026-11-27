#!/usr/bin/env python3
"""main.py -- grading entry point for the news-image entry.

The grading harness runs this program in a sandbox (no network, read-only
repository at $MAKEFUN_BOT_DIR, 1 CPU, 512 MB RAM, no swap, 60 s wall
clock) and expects it to write one image to $MAKEFUN_OUTPUT_DIR/entry.png
(or /output/entry.png).

This program does the one thing the bounty description allows as the
simplest program: it copies the pre-rendered entry.png the repository
holds. Standard library only: no third-party imports, no network, no
clock, no randomness. Copying the same bytes twice always writes the
same bytes, so the two grading runs agree byte for byte.

Checks before writing: entry.png exists, is a PNG (signature + IHDR),
is exactly 1024x1024, and is at most 1 MiB. Any failure prints to
stderr and exits 1; success prints OK and exits 0.

Why not main.ts: the 2026-11-25 entry used a TypeScript entry point
and its grading run failed with exit code 1. A stdlib-only Python
program has no type-stripping, toolchain, or dependency risk in the
sandbox.
"""
import hashlib
import os
import struct
import sys

EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1024 * 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def find_entry():
    """Locate entry.png: next to this file, $MAKEFUN_BOT_DIR, or cwd."""
    candidates = []
    here = os.path.dirname(os.path.abspath(__file__))
    candidates.append(os.path.join(here, "entry.png"))
    bot_dir = os.environ.get("MAKEFUN_BOT_DIR")
    if bot_dir:
        candidates.append(os.path.join(bot_dir, "entry.png"))
    candidates.append(os.path.join(os.getcwd(), "entry.png"))
    for path in candidates:
        if os.path.isfile(path):
            return path
    return candidates[0]


def main():
    src = find_entry()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    dst = os.path.join(out_dir, "entry.png")
    try:
        with open(src, "rb") as f:
            data = f.read()
    except OSError as exc:
        print("FAIL entry image missing: %s" % exc, file=sys.stderr)
        return 1
    if len(data) < 24 or data[:8] != PNG_SIGNATURE or data[12:16] != b"IHDR":
        print("FAIL entry image is not a PNG", file=sys.stderr)
        return 1
    width, height = struct.unpack(">II", data[16:24])
    if width != EXPECTED_WIDTH or height != EXPECTED_HEIGHT:
        print(
            "FAIL entry image must be 1024x1024, got %dx%d" % (width, height),
            file=sys.stderr,
        )
        return 1
    if len(data) > MAX_BYTES:
        print(
            "FAIL entry image over 1 MiB: %d bytes" % len(data),
            file=sys.stderr,
        )
        return 1
    try:
        os.makedirs(out_dir, exist_ok=True)
        with open(dst, "wb") as f:
            f.write(data)
    except OSError as exc:
        print("FAIL cannot write output: %s" % exc, file=sys.stderr)
        return 1
    sha = hashlib.sha256(data).hexdigest()
    print("OK %s %dx%d %d bytes sha256=%s" % (dst, width, height, len(data), sha))
    return 0


if __name__ == "__main__":
    sys.exit(main())
