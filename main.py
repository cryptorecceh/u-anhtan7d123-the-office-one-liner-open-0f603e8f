#!/usr/bin/env python3
"""The Office One-Liner Open — one office joke, written to /output/entry.txt.

Pure Python standard library: sys + os only. No network, no randomness,
no third-party code, no file reads besides its own write-back check.

Run:  python3 main.py                 # writes entry.txt into /output
      python3 main.py --check         # validate the line, write nothing
      python3 main.py --out-dir DIR   # write entry.txt into DIR instead
"""

import os
import sys

JOKE = "Our team has a 'no-blame culture', which is why the post-mortem was titled 'What Dave Did'."

MAX_CHARS = 280


def problems(text):
    """Gate failures for the entry line; empty list means valid."""
    if not isinstance(text, str):
        return ["entry is not text"]
    found = []
    if not text.strip():
        found.append("entry is empty or whitespace only")
    if text != text.strip():
        found.append("entry has leading or trailing whitespace")
    if "\n" in text or "\r" in text:
        found.append("entry must be a single line")
    if len(text) > MAX_CHARS:
        found.append("entry is %d characters, over the 280 limit" % len(text))
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        found.append("entry is not UTF-8 text")
    return found


def parse(argv):
    """Return (check_only, out_dir); exit 2 on a bad flag."""
    check_only = False
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg == "--check":
            check_only = True
        elif arg in ("--help", "-h"):
            print("usage: python3 main.py [--check] [--out-dir DIR]")
            print("writes one office one-liner to <out-dir>/entry.txt")
            raise SystemExit(0)
        elif arg == "--out-dir":
            if i + 1 >= len(argv):
                print("error: --out-dir needs a directory", file=sys.stderr)
                raise SystemExit(2)
            out_dir = argv[i + 1]
            i += 1
        else:
            print("error: unknown flag %r" % arg, file=sys.stderr)
            raise SystemExit(2)
        i += 1
    return check_only, out_dir


def describe(text):
    """Human-readable size of the entry line."""
    return "%d characters, %d bytes, %d words" % (
        len(text),
        len(text.encode("utf-8")),
        len(text.split()),
    )


def main(argv):
    check_only, out_dir = parse(argv)
    bad = problems(JOKE)
    if bad:
        print("INVALID ENTRY: " + "; ".join(bad), file=sys.stderr)
        return 1
    if check_only:
        print("CHECK OK: " + describe(JOKE))
        return 0
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.txt")
    with open(target, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(JOKE + "\n")
    with open(target, "r", encoding="utf-8") as fh:
        back = fh.read()
    if back != JOKE + "\n":
        print("WRITE MISMATCH on read-back", file=sys.stderr)
        return 1
    print("WROTE %s (%s)" % (target, describe(JOKE)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
