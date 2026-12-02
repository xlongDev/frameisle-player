#!/usr/bin/env python3
"""Render the deterministic Frameisle DMG Finder background."""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, PngImagePlugin


ROOT = Path(__file__).resolve().parent
DEFAULT_OUTPUT = ROOT / "dmg-background.png"
WIDTH = 720
HEIGHT = 420

# Frameisle palette: bright indigo field, warm play-key amber, quiet paper tint.
TOP_LEFT = (236, 240, 255)
BOTTOM_RIGHT = (255, 247, 235)
INDIGO = (112, 128, 240)
AMBER = (255, 182, 92)
DEEP_AMBER = (214, 126, 62)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def base_gradient() -> Image.Image:
    image = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    pixels = image.load()
    denominator = float(WIDTH + HEIGHT - 2)
    for y in range(HEIGHT):
        for x in range(WIDTH):
            t = (x + y) / denominator
            # Ease slightly so the center stays calm behind the install icons.
            eased = t * t * (3.0 - 2.0 * t)
            pixels[x, y] = (
                round(lerp(TOP_LEFT[0], BOTTOM_RIGHT[0], eased)),
                round(lerp(TOP_LEFT[1], BOTTOM_RIGHT[1], eased)),
                round(lerp(TOP_LEFT[2], BOTTOM_RIGHT[2], eased)),
                255,
            )
    return image


def draw_glow(image: Image.Image) -> None:
    glow = Image.new("RGBA", image.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(glow)
    draw.ellipse((10, 20, 320, 360), fill=(*INDIGO, 26))
    draw.ellipse((390, 10, 710, 360), fill=(*AMBER, 22))
    glow = glow.filter(ImageFilter.GaussianBlur(35))
    image.alpha_composite(glow)


def draw_film_frame(image: Image.Image) -> None:
    layer = Image.new("RGBA", image.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    draw.rounded_rectangle(
        (18, 16, 702, 404),
        radius=36,
        outline=(*INDIGO, 40),
        width=3,
    )
    # Perforations: quiet, evenly spaced, and too faint to compete with icons.
    for x in range(55, 690, 48):
        draw.rounded_rectangle(
            (x, 6, x + 18, 16), radius=4, fill=(*INDIGO, 30)
        )
        draw.rounded_rectangle(
            (x, 404, x + 18, 414), radius=4, fill=(*INDIGO, 30)
        )
    image.alpha_composite(layer)


def draw_arrow(image: Image.Image) -> None:
    shadow = Image.new("RGBA", image.size, (0, 0, 0, 0))
    shadow_draw = ImageDraw.Draw(shadow)
    shadow_draw.line(
        [(299, 220), (384, 220)], fill=(*DEEP_AMBER, 34), width=10, joint="curve"
    )
    shadow_draw.polygon(
        [(372, 190), (414, 220), (372, 250)], fill=(*DEEP_AMBER, 34)
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(3))
    image.alpha_composite(shadow)

    draw = ImageDraw.Draw(image)
    draw.line([(295, 214), (380, 214)], fill=(*AMBER, 255), width=9, joint="curve")
    draw.polygon([(368, 184), (410, 214), (368, 244)], fill=AMBER)


def render() -> Image.Image:
    image = base_gradient()
    draw_glow(image)
    draw_film_frame(image)
    draw_arrow(image)
    return image.convert("RGB")


def save_png(image: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    metadata = PngImagePlugin.PngInfo()
    metadata.add(b"sRGB", b"\x00")
    temporary = path.with_name(f".{path.name}.tmp")
    image.save(
        temporary,
        format="PNG",
        optimize=True,
        compress_level=9,
        pnginfo=metadata,
    )
    temporary.replace(path)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    arguments = parser.parse_args()
    output = arguments.output.resolve()
    save_png(render(), output)
    print(f"Rendered Frameisle DMG background: {output}")


if __name__ == "__main__":
    main()
