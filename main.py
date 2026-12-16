#!/usr/bin/env python3
"""Write the one-line bank text entry to disk.

Offline and deterministic: no network, no randomness, no input.
The entry text is embedded below and validated before writing.
"""

import os
import sys

ENTRY = "hi. checking account. $175 for a tattoo deposit at 2:11 a.m. i have $13. at least one of us is permanent now."


def validate(text):
    if not isinstance(text, str):
        raise ValueError("entry must be text")
    if not 1 <= len(text) <= 179:
        raise ValueError("entry must be between 1 and 179 characters")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    if text != text.strip():
        raise ValueError("entry must not have leading or trailing whitespace")
    # A bank text is plain printable prose: reject tabs and any other
    # control characters so the file on disk stays exactly one clean line.
    for char in text:
        if char == "\t" or ord(char) < 32 or ord(char) == 127:
            raise ValueError("entry must not contain control characters")
    if "  " in text:
        raise ValueError("entry must not contain doubled spaces")
    return text


def output_path():
    preferred_dir = "/output"
    if os.path.isdir(preferred_dir) and os.access(preferred_dir, os.W_OK):
        return os.path.join(preferred_dir, "entry.txt")
    return os.path.join(os.getcwd(), "entry.txt")


def main():
    try:
        text = validate(ENTRY)
    except ValueError as exc:
        print("invalid entry: " + str(exc), file=sys.stderr)
        return 1
    destination = output_path()
    try:
        with open(destination, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text + "\n")
    except OSError:
        # /output looked writable but the write still failed (full disk,
        # a race with permissions, ...). Fall back to the working
        # directory rather than losing the entry entirely, unless we
        # were already writing there.
        fallback = os.path.join(os.getcwd(), "entry.txt")
        if os.path.abspath(fallback) == os.path.abspath(destination):
            raise
        with open(fallback, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
