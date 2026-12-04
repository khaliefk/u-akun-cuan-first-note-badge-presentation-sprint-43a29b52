#!/usr/bin/env python3
"""Compose the FIRST NOTE badge presentation card (1024x1024).

With Pillow available, reads passport-detail.png (a crop of the real
SYMPHONY Detail Passport screenshot) and caption-font.ttf, composes
the card, and writes entry.png to the output directory
(MAKEFUN_OUTPUT_DIR when set, creating it when needed; otherwise
/output when it exists), also refreshing ./entry.png on a
best-effort basis so a read-only repo still succeeds. In a
stdlib-only sandbox where Pillow cannot be imported, copies the
bundled entry.png to the output directory instead, creating that
directory when needed. Both paths write identical bytes.
Output is fully deterministic: no randomness, no timestamps.
"""

import os
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent

CANVAS_W = 1024
CANVAS_H = 1024
NAVY = (12, 22, 52)
GOLD = (201, 162, 39)
GOLD_LIGHT = (232, 197, 92)

BAND_W = 1000
BAND_X = 12
# First render sat 6px too low: the caption nearly touched the bottom
# border while the top had room to spare. Shift the stack up and pull
# the caption a touch closer to Band B so top and bottom margins match.
BAND_A_Y = 16
DIVIDER_GAP = 12
DIVIDER_H = 2
CAPTION_GAP = 14
CAPTION_TEXT = "musetheone.ai  \u00b7  Pass #619  \u00b7  E4 E5 E4 G4 C4 G5 D5 A5"
CAPTION_SIZE = 30
BORDER_INSET = 5
BORDER_W = 2


def get_output_dir():
    """Return the grader output directory."""
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        return Path(env_dir)
    return Path("/output")


def fallback_copy():
    """Copy the bundled entry.png to the output directory (stdlib only)."""
    dest_dir = get_output_dir()
    dest_dir.mkdir(parents=True, exist_ok=True)
    src = HERE / "entry.png"
    dst = dest_dir / "entry.png"
    if os.path.abspath(src) != os.path.abspath(dst):
        shutil.copyfile(src, dst)


def compose_with_pillow(Image, ImageDraw, ImageFont):
    """Compose the card with Pillow and save it."""

    def scaled_band(img, box):
        """Crop box from img and resize to BAND_W wide, keeping aspect."""
        piece = img.crop(box)
        w, h = piece.size
        new_h = round(h * BAND_W / w)
        return piece.resize((BAND_W, new_h), Image.LANCZOS)

    asset = Image.open(HERE / "passport-detail.png").convert("RGB")

    band_a = scaled_band(asset, (0, 0, 1900, 880))
    band_b = scaled_band(asset, (30, 1680, 850, 2040))

    canvas = Image.new("RGB", (CANVAS_W, CANVAS_H), NAVY)
    draw = ImageDraw.Draw(canvas)

    canvas.paste(band_a, (BAND_X, BAND_A_Y))

    divider_y = BAND_A_Y + band_a.height + DIVIDER_GAP
    draw.rectangle(
        [BAND_X, divider_y, BAND_X + BAND_W - 1, divider_y + DIVIDER_H - 1],
        fill=GOLD,
    )

    band_b_y = divider_y + DIVIDER_H + DIVIDER_GAP
    canvas.paste(band_b, (BAND_X, band_b_y))

    font = ImageFont.truetype(str(HERE / "caption-font.ttf"), CAPTION_SIZE)
    bbox = draw.textbbox((0, 0), CAPTION_TEXT, font=font)
    text_w = bbox[2] - bbox[0]
    text_x = (CANVAS_W - text_w) // 2 - bbox[0]
    text_y = band_b_y + band_b.height + CAPTION_GAP - bbox[1]
    draw.text((text_x, text_y), CAPTION_TEXT, font=font, fill=GOLD_LIGHT)

    draw.rectangle(
        [
            BORDER_INSET,
            BORDER_INSET,
            CANVAS_W - BORDER_INSET - 1,
            CANVAS_H - BORDER_INSET - 1,
        ],
        outline=GOLD,
        width=BORDER_W,
    )

    dest_dir = get_output_dir()
    if os.environ.get("MAKEFUN_OUTPUT_DIR"):
        dest_dir.mkdir(parents=True, exist_ok=True)
        canvas.save(dest_dir / "entry.png", format="PNG", optimize=True)
        if os.path.abspath(dest_dir) != os.path.abspath(HERE):
            try:
                canvas.save(HERE / "entry.png", format="PNG", optimize=True)
            except OSError:
                pass
    elif dest_dir.is_dir():
        canvas.save(dest_dir / "entry.png", format="PNG", optimize=True)
        try:
            canvas.save(HERE / "entry.png", format="PNG", optimize=True)
        except OSError:
            pass
    else:
        canvas.save(HERE / "entry.png", format="PNG", optimize=True)


def main():
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        fallback_copy()
        return
    compose_with_pillow(Image, ImageDraw, ImageFont)


if __name__ == "__main__":
    main()
