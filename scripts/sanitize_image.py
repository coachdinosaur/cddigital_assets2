#!/usr/bin/env python3
"""Decode and re-encode a raster image as metadata-free PNG."""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image


def sanitize(source: Path, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(source) as opened:
        mode = "RGBA" if "A" in opened.getbands() or "transparency" in opened.info else "RGB"
        image = opened.convert(mode)
        if max(image.size) > 1000:
            image.thumbnail((1000, 1000), Image.Resampling.LANCZOS)
        if mode == "RGB" and image.size == (1000, 1000):
            image = image.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG)
        image.save(destination, format="PNG", optimize=True, compress_level=9)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    sanitize(args.source, args.destination)


if __name__ == "__main__":
    main()
