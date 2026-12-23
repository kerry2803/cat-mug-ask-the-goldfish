#!/usr/bin/env python3
"""Ask the Goldfish. He'll Tell You It Wasn't Me.

Writes the champion 1024x1024 picture to $MAKEFUN_OUTPUT_DIR/entry.png.
Stdlib only: the picture is stored as base64 parts beside this file.
"""
import base64
import os


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    parts = []
    index = 0
    while True:
        path = os.path.join(here, "data%d.txt" % index)
        if not os.path.exists(path):
            break
        with open(path, "r", encoding="ascii") as handle:
            parts.append(handle.read().strip())
        index += 1
    if not parts:
        raise SystemExit("no image data parts found")
    image = base64.b64decode("".join(parts))
    if image[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit("decoded image is not a PNG")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    with open(out_path, "wb") as handle:
        handle.write(image)
    with open(out_path, "rb") as handle:
        written = handle.read()
    assert written == image, "entry.png read-back mismatch"
    assert len(written) <= 1024 * 1024, "entry.png exceeds 1 MiB"
    assert len(parts) >= 2, "expected split image data parts"


if __name__ == "__main__":
    main()
