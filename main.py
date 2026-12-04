#!/usr/bin/env python3
"""Compose the FIRST NOTE badge presentation card (1024x1024).

Reads passport-detail.png (a crop of the real SYMPHONY Detail Passport
screenshot) and caption-font.ttf, then writes entry.png to
/output/entry.png when /output exists (also trying ./entry.png on a
best-effort basis), and to ./entry.png otherwise.
Output is fully deterministic: no randomness, no timestamps.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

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


def scaled_band(img, box):
    """Crop box from img and resize to BAND_W wide, keeping aspect."""
    piece = img.crop(box)
    w, h = piece.size
    new_h = round(h * BAND_W / w)
    return piece.resize((BAND_W, new_h), Image.LANCZOS)


def main():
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

    output_dir = Path("/output")
    if output_dir.is_dir():
        canvas.save(output_dir / "entry.png", format="PNG", optimize=True)
        try:
            canvas.save(HERE / "entry.png", format="PNG", optimize=True)
        except OSError:
            pass
    else:
        canvas.save(HERE / "entry.png", format="PNG", optimize=True)


if __name__ == "__main__":
    main()
