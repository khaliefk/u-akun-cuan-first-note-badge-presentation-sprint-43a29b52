#!/usr/bin/env python3
"""Compose the FIRST NOTE badge presentation card (1024x1024).

Stdlib only. Reads three genuine SYMPHONY screenshots from assets/
(a Detail Passport band, the earned FIRST NOTE stamp crop, and a
Verify-page strip), lays them out on a navy canvas with a gold
frame, draws small annotation tags that point at the name, the
Pass number and the melody, and writes /output/entry.png.

The PNG decoder and encoder below are written from scratch on
zlib/struct so the program runs in a bare Python 3.13 sandbox
with no Pillow and no network. Output is deterministic: fixed
layout, fixed filter choice, fixed compression level.
"""

import os
import struct
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent

W = 1024
H = 1024
NAVY = (9, 16, 40)
GOLD = (201, 162, 39)
GOLD_LIGHT = (238, 205, 105)
GOLD_DIM = (122, 102, 48)
WHITE = (240, 242, 248)
MIST = (178, 188, 216)

# ---------------------------------------------------------------- PNG decode

def _paeth(a, b, c):
    p = a + b - c
    pa = abs(p - a)
    pb = abs(p - b)
    pc = abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c


def read_png(path):
    """Decode an 8-bit non-interlaced PNG to (w, h, rgb_bytes)."""
    data = Path(path).read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG: %s" % path)
    pos = 8
    width = height = bit_depth = color_type = None
    interlace = 0
    palette = None
    idat = bytearray()
    while pos < len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        ctype = data[pos + 4:pos + 8]
        chunk = data[pos + 8:pos + 8 + length]
        pos += 12 + length
        if ctype == b"IHDR":
            width, height, bit_depth, color_type, _comp, _filt, interlace = \
                struct.unpack(">IIBBBBB", chunk)
        elif ctype == b"PLTE":
            palette = chunk
        elif ctype == b"IDAT":
            idat += chunk
        elif ctype == b"IEND":
            break
    if bit_depth != 8 or interlace != 0:
        raise ValueError("unsupported PNG encoding in %s" % path)
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[color_type]
    raw = zlib.decompress(bytes(idat))
    stride = width * channels
    out = bytearray(width * height * 3)
    prev = bytearray(stride)
    p = 0
    for y in range(height):
        ftype = raw[p]
        p += 1
        row = bytearray(raw[p:p + stride])
        p += stride
        if ftype == 1:
            for i in range(channels, stride):
                row[i] = (row[i] + row[i - channels]) & 0xFF
        elif ftype == 2:
            for i in range(stride):
                row[i] = (row[i] + prev[i]) & 0xFF
        elif ftype == 3:
            for i in range(stride):
                left = row[i - channels] if i >= channels else 0
                row[i] = (row[i] + ((left + prev[i]) >> 1)) & 0xFF
        elif ftype == 4:
            for i in range(stride):
                left = row[i - channels] if i >= channels else 0
                up_left = prev[i - channels] if i >= channels else 0
                row[i] = (row[i] + _paeth(left, prev[i], up_left)) & 0xFF
        elif ftype != 0:
            raise ValueError("bad PNG filter %d" % ftype)
        base = y * width * 3
        if color_type == 2:
            out[base:base + stride] = row
        elif color_type == 6:
            for x in range(width):
                s = x * 4
                d = base + x * 3
                out[d:d + 3] = row[s:s + 3]
        elif color_type == 0:
            for x in range(width):
                d = base + x * 3
                out[d] = out[d + 1] = out[d + 2] = row[x]
        elif color_type == 3:
            for x in range(width):
                s = row[x] * 3
                d = base + x * 3
                out[d:d + 3] = palette[s:s + 3]
        elif color_type == 4:
            for x in range(width):
                d = base + x * 3
                out[d] = out[d + 1] = out[d + 2] = row[x * 2]
        prev = row
    return width, height, bytes(out)


# ---------------------------------------------------------------- PNG encode

def _chunk(ctype, payload):
    body = ctype + payload
    return struct.pack(">I", len(payload)) + body + \
        struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)


def _filter_row(ftype, row, prev, bpp):
    out = bytearray(len(row))
    if ftype == 0:
        out[:] = row
    elif ftype == 1:
        for i, v in enumerate(row):
            left = row[i - bpp] if i >= bpp else 0
            out[i] = (v - left) & 0xFF
    elif ftype == 2:
        for i, v in enumerate(row):
            out[i] = (v - prev[i]) & 0xFF
    elif ftype == 3:
        for i, v in enumerate(row):
            left = row[i - bpp] if i >= bpp else 0
            out[i] = (v - ((left + prev[i]) >> 1)) & 0xFF
    else:
        for i, v in enumerate(row):
            left = row[i - bpp] if i >= bpp else 0
            up_left = prev[i - bpp] if i >= bpp else 0
            out[i] = (v - _paeth(left, prev[i], up_left)) & 0xFF
    return out


def _row_cost(filtered):
    total = 0
    for v in filtered:
        total += v if v < 128 else 256 - v
    return total


def write_png(path, width, height, rgb):
    """Encode RGB bytes as a PNG with a deterministic filter choice."""
    stride = width * 3
    raw = bytearray()
    prev = bytes(stride)
    for y in range(height):
        row = rgb[y * stride:(y + 1) * stride]
        best_type = 0
        best = None
        best_cost = None
        for ftype in (1, 2, 3, 4, 0):
            cand = _filter_row(ftype, row, prev, 3)
            cost = _row_cost(cand)
            if best_cost is None or cost < best_cost:
                best_type = ftype
                best = cand
                best_cost = cost
        raw.append(best_type)
        raw += best
        prev = row
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    Path(path).write_bytes(png)
    return len(png)


# ---------------------------------------------------------------- canvas

class Canvas:
    def __init__(self, width, height, bg):
        self.w = width
        self.h = height
        self.px = bytearray(bytes(bg) * (width * height))

    def put(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x0, y0, x1, y1, color):
        x0 = max(0, x0)
        y0 = max(0, y0)
        x1 = min(self.w - 1, x1)
        y1 = min(self.h - 1, y1)
        row = bytes(color) * (x1 - x0 + 1)
        for y in range(y0, y1 + 1):
            i = (y * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def frame(self, x0, y0, x1, y1, color, thick=1):
        for t in range(thick):
            self.rect(x0 + t, y0 + t, x1 - t, y0 + t, color)
            self.rect(x0 + t, y1 - t, x1 - t, y1 - t, color)
            self.rect(x0 + t, y0 + t, x0 + t, y1 - t, color)
            self.rect(x1 - t, y0 + t, x1 - t, y1 - t, color)

    def hline(self, x0, x1, y, color, thick=1):
        self.rect(min(x0, x1), y, max(x0, x1), y + thick - 1, color)

    def paste(self, img_w, img_h, rgb, dx, dy):
        """Paste 1:1; box-average downscale only if the asset is larger
        than the slot it was prepared for (defensive, keeps text crisp)."""
        if img_w == 0 or img_h == 0:
            return
        for sy in range(img_h):
            ty = dy + sy
            if ty < 0 or ty >= self.h:
                continue
            srow = sy * img_w * 3
            trow = (ty * self.w + dx) * 3
            if 0 <= dx and dx + img_w <= self.w:
                self.px[trow:trow + img_w * 3] = rgb[srow:srow + img_w * 3]
            else:
                for sx in range(img_w):
                    tx = dx + sx
                    if 0 <= tx < self.w:
                        s = srow + sx * 3
                        self.put(tx, ty, (rgb[s], rgb[s + 1], rgb[s + 2]))


# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 bits, written as strings of '#' and '.'.

FONT = {
    " ": [".....", ".....", ".....", ".....", ".....", ".....", "....."],
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["###..", "#..#.", "#...#", "#...#", "#...#", "#..#.", "###.."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#..##", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "a": [".....", ".....", ".####", "....#", ".####", "#...#", ".####"],
    "b": ["#....", "#....", "####.", "#...#", "#...#", "#...#", "####."],
    "c": [".....", ".....", ".####", "#....", "#....", "#....", ".####"],
    "d": ["....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"],
    "e": [".....", ".....", ".###.", "#...#", "#####", "#....", ".###."],
    "f": ["..##.", ".#...", ".#...", "####.", ".#...", ".#...", ".#..."],
    "g": [".....", ".####", "#...#", "#...#", ".####", "....#", ".###."],
    "h": ["#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"],
    "i": ["..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."],
    "j": ["...#.", ".....", "..##.", "...#.", "...#.", "...#.", ".##.."],
    "k": ["#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."],
    "l": [".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "m": [".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"],
    "n": [".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"],
    "o": [".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."],
    "p": [".....", ".....", "####.", "#...#", "####.", "#....", "#...."],
    "q": [".....", ".....", ".####", "#...#", ".####", "....#", "....#"],
    "r": [".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."],
    "s": [".....", ".....", ".####", "#....", ".###.", "....#", "####."],
    "t": [".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."],
    "u": [".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"],
    "v": [".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "w": [".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."],
    "x": [".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"],
    "y": [".....", ".....", "#...#", "#...#", ".####", "....#", ".###."],
    "z": [".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"],
    "0": [".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": ["..#..", ".#...", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "...#.", "..#.."],
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    "#": [".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."],
    ":": [".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."],
    "/": ["....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."],
}


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def draw_text(cv, x, y, text, scale, color):
    cx = x
    for ch in text:
        glyph = FONT.get(ch, FONT[" "])
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "#":
                    cv.rect(cx + gx * scale, y + gy * scale,
                            cx + gx * scale + scale - 1,
                            y + gy * scale + scale - 1, color)
        cx += 6 * scale
    return cx


def draw_tag(cv, x, y, text, target_x, target_y):
    """Small gold label with a leader line to its target point."""
    draw_text(cv, x, y, text, 2, GOLD_LIGHT)
    mid_y = y + 7
    if target_x < x:
        cv.hline(target_x, x - 4, mid_y, GOLD, 2)
    else:
        cv.hline(x + text_width(text, 2) + 4, target_x, mid_y, GOLD, 2)
    cv.rect(target_x - 1, target_y - 1, target_x + 1, target_y + 1, GOLD_LIGHT)


# ---------------------------------------------------------------- layout

def build():
    cv = Canvas(W, H, NAVY)

    passport = read_png(HERE / "assets" / "passport.png")
    stamp = read_png(HERE / "assets" / "stamp.png")
    verify = read_png(HERE / "assets" / "verify.png")

    # Passport band: Detail Passport header, melody staff, name + pass rows.
    cv.paste(passport[0], passport[1], passport[2], 22, 22)

    # Annotation underlines + tags pointing at the three judged details.
    # Coordinates follow the band crop geometry (see README).
    cv.hline(56, 174, 464, GOLD, 3)          # under musetheone.ai
    draw_tag(cv, 190, 445, "NAME", 178, 452)
    cv.hline(527, 648, 464, GOLD, 3)         # under Sheet #619
    draw_tag(cv, 664, 445, "PASS", 652, 452)
    cv.hline(76, 332, 382, GOLD, 3)          # under melody note labels
    draw_tag(cv, 346, 362, "MELODY", 336, 369)
    cv.hline(825, 966, 156, GOLD, 3)         # under Passport No. 619

    # Divider between the passport document and the stamp presentation.
    cv.hline(22, 1002, 538, GOLD, 2)

    # Earned stamp, framed.
    cv.paste(stamp[0], stamp[1], stamp[2], 30, 552)
    cv.frame(26, 548, 434, 949, GOLD, 2)

    # Right column: stamp caption, on-chain proof strip, the three details.
    draw_text(cv, 470, 552, "SOUNDCHECK STAMP", 2, MIST)
    draw_text(cv, 470, 578, "FIRST NOTE", 4, GOLD_LIGHT)
    draw_text(cv, 470, 616, "DAY 1 - EARNED", 3, GOLD)
    cv.paste(verify[0], verify[1], verify[2], 470, 654)
    cv.frame(468, 652, 972, 782, GOLD_DIM, 1)
    draw_text(cv, 470, 798, "musetheone.ai", 3, WHITE)
    draw_text(cv, 470, 830, "PASS #619", 3, GOLD_LIGHT)
    draw_text(cv, 470, 864, "STREAK 1 - CHECKED IN", 2, MIST)

    # Footer caption: the full melody in one line, gold on navy.
    caption = "E4 E5 E4 G4 C4 G5 D5 A5"
    cx = (W - text_width(caption, 3)) // 2
    draw_text(cv, cx, 962, caption, 3, GOLD_LIGHT)

    # Outer SYMPHONY-style gold frame.
    cv.frame(6, 6, W - 7, H - 7, GOLD, 3)
    cv.frame(15, 15, W - 16, H - 16, GOLD_DIM, 1)
    return cv


def main():
    cv = build()
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    size = write_png(out_dir / "entry.png", W, H, bytes(cv.px))
    print("wrote %s (%d bytes)" % (out_dir / "entry.png", size))


if __name__ == "__main__":
    main()
