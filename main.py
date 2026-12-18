#!/usr/bin/env python3
# Router's one-line complaint -> entry.txt. handwritten dec18
#
# Steps, in order: (1) gate the fixed line -- it must be non-empty,
# one physical line, and no longer than MAX_CHARS; (2) write it plus
# a trailing newline into MAKEFUN_OUTPUT_DIR (default /output) via a
# temporary file renamed over entry.txt; (3) read the file back and
# compare byte for byte before reporting success.

import os
import sys
from pathlib import Path

TEXT = "I die every night at 9 because your whole family calls it 'just checking' and brings 14 devices, a 4K film and a firmware update from 2019."
MAX_CHARS = 280


def gate(text, cap):
    """Collect every gate failure; empty list means publishable."""
    failures = []
    if len(text.strip()) == 0:
        failures.append("empty")
    if "\n" in text:
        failures.append("contains newline")
    if len(text) > cap:
        failures.append("length %d > cap %d" % (len(text), cap))
    return failures


def store(folder, data):
    folder.mkdir(parents=True, exist_ok=True)
    final = folder / "entry.txt"
    pending = folder / "entry.txt.pending"
    pending.write_bytes(data)
    pending.chmod(0o644)
    os.replace(pending, final)
    return final


def main():
    failures = gate(TEXT, MAX_CHARS)
    if failures:
        print("gate: " + "; ".join(failures), file=sys.stderr)
        return 1
    data = (TEXT + "\n").encode("utf-8")
    final = store(Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"), data)
    if final.read_bytes() != data:
        print("error: readback mismatch", file=sys.stderr)
        return 1
    print("wrote %s (%d of %d characters)" % (final, len(TEXT), MAX_CHARS))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
