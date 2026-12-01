#!/usr/bin/env python3
"""The Dinner Table Argument Line — entry program.

Writes one plain-text sentence (a single line, an unpopular food opinion
that could spark an argument at any dinner table) to
$MAKEFUN_OUTPUT_DIR/entry.txt (default /output/entry.txt), then verifies
the written file byte-for-byte against the expected text by size and
SHA-256. Fails loudly on any mismatch.

Python 3 standard library only; no network, no files read besides this
script itself.
"""

import hashlib
import os
import sys
import unicodedata

ENTRY = "Sushi is just cold rice wearing a fish hat, and we all agreed to pay too much for it."

MIN_CHARS = 1
MAX_CHARS = 180


def fail(message):
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


def main():
    text = ENTRY

    # Gate checks: UTF-8, 1-180 characters, not only whitespace, one line.
    try:
        data = text.encode("utf-8")
    except UnicodeEncodeError as exc:
        fail(f"entry is not valid UTF-8: {exc}")

    chars = len(text)
    if chars < MIN_CHARS or chars > MAX_CHARS:
        fail(f"entry is {chars} characters, outside the 1-180 gate")
    if not text.strip():
        fail("entry is only whitespace")
    if "\n" in text or "\r" in text:
        fail("entry must be a single line")
    bad_controls = [ch for ch in text if unicodedata.category(ch) == "Cc"]
    if bad_controls:
        fail(
            "entry contains control characters: "
            + ", ".join(f"U+{ord(ch):04X}" for ch in bad_controls)
        )

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")

    with open(out_path, "wb") as handle:
        handle.write(data)

    # Verify the copy: size and SHA-256 must match the expected bytes.
    with open(out_path, "rb") as handle:
        written = handle.read()
    if len(written) != len(data):
        fail(
            f"size mismatch after write: wrote {len(written)} bytes, "
            f"expected {len(data)}"
        )
    if hashlib.sha256(written).hexdigest() != hashlib.sha256(data).hexdigest():
        fail("SHA-256 mismatch after write: entry.txt does not match the entry")

    print(f"Wrote {out_path} ({chars} characters, {len(data)} bytes)")
    print(f"SHA-256: {hashlib.sha256(data).hexdigest()}")


if __name__ == "__main__":
    main()
