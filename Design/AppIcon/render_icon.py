#!/usr/bin/env python3
"""Render the Frameisle (帧屿) master icon and its Icon Composer layers.

The artwork is drawn at 4x and downsampled with Lanczos, so the same source
produces the 1024 px master and the three editable Icon Composer layers.
Run from anywhere; output paths are relative to this file.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, PngImagePlugin

ROOT = Path(__file__).resolve().parent
MASTER = ROOT / "Frameisle-StaticMaster-1024.png"
ASSETS = ROOT / "Frameisle.icon" / "Assets"
DISPLAY_MASTER = ROOT / "Frameisle-DisplayRounded-1024.png"
PROJECT_ROOT = ROOT.parent.parent
APP_ICON_DISPLAY = (
    PROJECT_ROOT / "Apps/Mac/Resources/Assets.xcassets"
    / "AppIconDisplay.imageset" / "AppIconDisplay.png"
)
WEBSITE_ASSETS = PROJECT_ROOT / "Website/public/assets"

S = 4
N = 1024 * S


def box(coords: tuple[int, int, int, int]) -> tuple[int, int, int, int]:
    return tuple(int(value * S) for value in coords)


def png_info() -> PngImagePlugin.PngInfo:
    info = PngImagePlugin.PngInfo()
    info.add(b"sRGB", b"\x00")
    return info


def save_rgb(image: Image.Image, path: Path) -> None:
    image.convert("RGB").resize((1024, 1024), Image.Resampling.LANCZOS).save(
        path, format="PNG", optimize=True, compress_level=9, pnginfo=png_info()
    )


def save_rgba(image: Image.Image, path: Path) -> None:
    image.resize((1024, 1024), Image.Resampling.LANCZOS).save(
        path, format="PNG", optimize=True, compress_level=9, pnginfo=png_info()
    )


def save_resized_rgba(image: Image.Image, path: Path, size: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    image.resize((size, size), Image.Resampling.LANCZOS).save(
        path, format="PNG", optimize=True, compress_level=9, pnginfo=png_info()
    )


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, indent=2, ensure_ascii=True) + "\n", encoding="utf-8"
    )


yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)

# Bright indigo field. It needs to separate from a dark Dock: the old navy
# blended into the desktop and made the whole icon look physically smaller.
gradient = np.clip(((xx - 80 * S) + (yy - 120 * S)) / (1700 * S), 0, 1)
light = np.array([153.0, 170.0, 255.0], dtype=np.float32)
dark = np.array([112.0, 128.0, 240.0], dtype=np.float32)
bg_rgb = light[None, None, :] * (1.0 - gradient[:, :, None]) + dark[None, None, :] * gradient[:, :, None]
background = Image.fromarray(np.clip(bg_rgb, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")

# One bold foreground mark, centered on the 1024 canvas. An earlier draft
# placed it 36 px high to leave room for a waterline that was later removed.
# Do not reintroduce that offset.
# The frame is large enough to read at 16 px.
frame = Image.new("RGBA", (N, N), (0, 0, 0, 0))
outer = Image.new("L", (N, N), 0)
ImageDraw.Draw(outer).rounded_rectangle(box((112, 198, 912, 826)), radius=104 * S, fill=255)
inner = Image.new("L", (N, N), 0)
ImageDraw.Draw(inner).rounded_rectangle(box((190, 276, 834, 748)), radius=64 * S, fill=255)

# Three broad perforations per edge; no hairline details that vanish at 64 px.
perforations = Image.new("L", (N, N), 0)
pd = ImageDraw.Draw(perforations)
for px in (300, 472, 644):
    pd.rounded_rectangle(box((px, 216, px + 64, 250)), radius=9 * S, fill=255)
    pd.rounded_rectangle(box((px, 774, px + 64, 808)), radius=9 * S, fill=255)

ring_mask = Image.fromarray(
    np.clip(
        np.asarray(outer, dtype=np.int16)
        - np.asarray(inner, dtype=np.int16)
        - np.asarray(perforations, dtype=np.int16),
        0,
        255,
    ).astype(np.uint8),
    mode="L",
)
frame_layer = np.dstack(
    (np.full((N, N, 3), 250, dtype=np.uint8), np.asarray(ring_mask, dtype=np.uint8))
)
frame = Image.alpha_composite(frame, Image.fromarray(frame_layer, mode="RGBA"))

# The recessed screen inside the frame keeps the play key legible.
screen = Image.new("RGBA", (N, N), (0, 0, 0, 0))
screen.paste(Image.new("RGBA", (N, N), (24, 34, 102, 255)), (0, 0), inner)
frame = Image.alpha_composite(frame, screen)

# Warm play key on its own layer, so Icon Composer keeps it editable.
key = Image.new("RGBA", (N, N), (0, 0, 0, 0))
key_mask = Image.new("L", (N, N), 0)
ImageDraw.Draw(key_mask).polygon(
    [box((414, 362)), box((414, 662)), box((654, 512))], fill=255
)
key_mask = key_mask.filter(ImageFilter.GaussianBlur(1.2 * S))
key_gradient = np.clip((yy - 362 * S) / (300 * S), 0, 1)
key_top = np.array([255.0, 222.0, 112.0], dtype=np.float32)
key_bottom = np.array([255.0, 126.0, 62.0], dtype=np.float32)
key_rgb = key_top[None, None, :] * (1.0 - key_gradient[:, :, None]) + key_bottom[None, None, :] * key_gradient[:, :, None]
key_layer = np.dstack((np.clip(key_rgb, 0, 255).astype(np.uint8), np.asarray(key_mask, dtype=np.uint8)))
key = Image.alpha_composite(key, Image.fromarray(key_layer, mode="RGBA"))

master = Image.alpha_composite(background, frame)
master = Image.alpha_composite(master, key)

ASSETS.mkdir(parents=True, exist_ok=True)
save_rgb(background, ASSETS / "01-Background.png")
save_rgba(frame, ASSETS / "03-RearRibbons.png")
save_rgba(key, ASSETS / "04-PlayTriangle.png")
save_rgb(master, MASTER)

# A baked-rounded variant. It is both the production AppIcon master and the
# source for places where we draw the logo ourselves (About, Welcome, README,
# website). Apple normally recommends square layers so the system can mask
# them, but third-party uninstallers read the raw PNG and showed Frameisle as
# a square; baking the macOS-like rounded silhouette keeps those surfaces
# consistent without adding a white rim or a separate inner frame.
display = master.copy().convert("RGBA")
display_mask = Image.new("L", (N, N), 0)
ImageDraw.Draw(display_mask).rounded_rectangle(
    (0, 0, N - 1, N - 1), radius=224 * S, fill=255
)
display.putalpha(display_mask)
save_rgba(display, DISPLAY_MASTER)

save_resized_rgba(display, APP_ICON_DISPLAY, 1024)
write_json(
    APP_ICON_DISPLAY.parent / "Contents.json",
    {
        "images": [{"filename": "AppIconDisplay.png", "idiom": "universal"}],
        "info": {"author": "xcode", "version": 1},
    },
)

for filename, size in (
    ("frameisle-icon-rounded.png", 1024),
    ("frameisle-icon-rounded-32.png", 32),
    ("frameisle-icon-rounded-180.png", 180),
    ("frameisle-icon-rounded-256.png", 256),
    ("frameisle-icon-rounded-512.png", 512),
):
    save_resized_rgba(display, WEBSITE_ASSETS / filename, size)

print(
    f"Rendered {MASTER}, {DISPLAY_MASTER}, Icon Composer layers in {ASSETS}, "
    f"and rounded display assets in {WEBSITE_ASSETS}"
)
