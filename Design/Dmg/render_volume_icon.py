#!/usr/bin/env python3
"""Render the Frameisle DMG volume icon with MangoDisk-like visual padding.

The mounted volume icon is rendered at the same Finder desktop icon size as
other disks. To make Frameisle look no larger than MangoDisk, the artwork is
inset inside a transparent 1024x1024 ICNS canvas instead of filling it.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, PngImagePlugin


ROOT = Path(__file__).resolve().parent
DEFAULT_SOURCE = ROOT.parent / "AppIcon" / "Frameisle-DisplayRounded-1024.png"
DEFAULT_OUTPUT = ROOT / "Frameisle-VolumeIcon.icns"

CANVAS_SIZE = 1024
ARTWORK_SCALE = 0.79

ICONSET_IMAGES = {
    "icon_16x16.png": 16,
    "icon_16x16@2x.png": 32,
    "icon_32x32.png": 32,
    "icon_32x32@2x.png": 64,
    "icon_128x128.png": 128,
    "icon_128x128@2x.png": 256,
    "icon_256x256.png": 256,
    "icon_256x256@2x.png": 512,
    "icon_512x512.png": 512,
    "icon_512x512@2x.png": 1024,
}


def resize_rgba(image: Image.Image, size: int) -> Image.Image:
    """Downsample premultiplied RGBA so the rounded edge keeps clean alpha."""
    premultiplied = image.convert("RGBa")
    if size != image.width:
        premultiplied = premultiplied.resize((size, size), Image.Resampling.LANCZOS)
    return premultiplied.convert("RGBA")


def render_padded_artwork(source: Image.Image, scale: float) -> Image.Image:
    if source.size != (CANVAS_SIZE, CANVAS_SIZE):
        raise SystemExit(f"source must be {CANVAS_SIZE}x{CANVAS_SIZE}; found {source.size}")
    if source.mode != "RGBA":
        raise SystemExit(f"source must be RGBA; found {source.mode}")

    inner_size = max(1, min(CANVAS_SIZE, round(CANVAS_SIZE * scale)))
    inset = (CANVAS_SIZE - inner_size) // 2
    artwork = resize_rgba(source, inner_size)

    canvas = Image.new("RGBA", (CANVAS_SIZE, CANVAS_SIZE), (0, 0, 0, 0))
    canvas.alpha_composite(artwork, (inset, inset))
    return canvas


def save_iconset_png(image: Image.Image, path: Path) -> None:
    metadata = PngImagePlugin.PngInfo()
    metadata.add(b"sRGB", b"\x00")
    image.save(path, format="PNG", optimize=True, compress_level=9, pnginfo=metadata)


def render(source_path: Path, output_path: Path, scale: float) -> None:
    source = Image.open(source_path)
    source.load()
    padded = render_padded_artwork(source, scale)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="frameisle-volume-icon.") as temporary:
        iconset = Path(temporary) / "Frameisle.iconset"
        iconset.mkdir()
        for filename, size in ICONSET_IMAGES.items():
            save_iconset_png(resize_rgba(padded, size), iconset / filename)

        temporary_icns = output_path.with_name(f".{output_path.name}.{os.getpid()}.icns")
        subprocess.run(
            ["iconutil", "-c", "icns", str(iconset), "-o", str(temporary_icns)],
            check=True,
        )
        os.replace(temporary_icns, output_path)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--scale", type=float, default=ARTWORK_SCALE)
    arguments = parser.parse_args()

    if not 0.05 <= arguments.scale <= 1.0:
        raise SystemExit("--scale must be between 0.05 and 1.0")

    render(arguments.source.resolve(), arguments.output.resolve(), arguments.scale)
    print(f"Rendered Frameisle DMG volume icon: {arguments.output.resolve()}")


if __name__ == "__main__":
    main()
