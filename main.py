#!/usr/bin/env python3
"""Write this entry's one-line elevator excuse to the output directory."""

import os
import tempfile

ENTRY = (
    "I'm not stuck — I'm staging an intervention: you two have pressed "
    "'close door' on strangers for years, and we need to talk about it."
)


MAX_CHARS = 280


def validated_payload() -> bytes:
    """Return the entry as UTF-8 bytes after checking it stays one line."""
    text = ENTRY.strip()
    if not text:
        raise ValueError("entry text must not be empty")
    if "\n" in text or "\r" in text:
        raise ValueError("entry text must be a single line")
    if len(text) > MAX_CHARS:
        raise ValueError("entry text exceeds the one-line length limit")
    payload = (text + "\n").encode("utf-8")
    payload.decode("utf-8")  # round-trip check: bytes are valid UTF-8
    return payload


def main() -> None:
    payload = validated_payload()
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    target = os.path.join(output_dir, "entry.txt")
    # Write to a sibling temp file first, then rename, so entry.txt is
    # never observed half-written.
    fd, temp_path = tempfile.mkstemp(dir=output_dir, prefix="entry-")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(payload)
        os.chmod(temp_path, 0o644)
        os.replace(temp_path, target)
    except BaseException:
        if os.path.exists(temp_path):
            os.unlink(temp_path)
        raise
    with open(target, "rb") as handle:
        written = handle.read()
    if written != payload:
        raise RuntimeError("entry.txt bytes do not match the validated payload")


if __name__ == "__main__":
    main()
