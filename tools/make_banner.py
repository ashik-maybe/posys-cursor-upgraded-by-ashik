#!/usr/bin/env python3
"""Generate docs/showcase/banner.png — the README hero banner.

Title 'Posy's Cursor / Upgraded by ashik' over a dark backdrop, with a
tile row of signature cursors (pointer/hand/hourglass) from several
Improved themes. Font: Liberation Sans (system), bold for the title.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cursorlib import decode_frame, parse_ani, parse_cur  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "showcase" / "banner.png"
W, H = 1800, 560
BG = (16, 18, 22)
TITLE_FONT = "/usr/share/fonts/liberation-sans-fonts/LiberationSans-Bold.ttf"
SUB_FONT = "/usr/share/fonts/liberation-sans-fonts/LiberationSans-Regular.ttf"
ACCENT = (125, 211, 252)


def largest_frame(path):
    data = path.read_bytes()
    if path.suffix.lower() == ".ani":
        frames_list, _ = parse_ani(data)
        frames = parse_cur(frames_list[0])
    else:
        frames = parse_cur(data)
    master = max(frames, key=lambda f: f["size"])
    return decode_frame(master)


def main():
    canvas = Image.new("RGBA", (W, H), BG + (255,))
    draw = ImageDraw.Draw(canvas)
    # subtle vertical gradient bands
    for y in range(H):
        t = y / H
        shade = int(16 + 22 * t)
        draw.line([(0, y), (W, y)], fill=(shade, shade + 2, shade + 8, 255))

    title1 = ImageFont.truetype(TITLE_FONT, 104)
    title2 = ImageFont.truetype(TITLE_FONT, 104)
    sub = ImageFont.truetype(SUB_FONT, 34)
    x = 80
    draw.text((x, 70), "Posy's Cursor", font=title1, fill=(245, 247, 250, 255))
    draw.text((x, 195), "Upgraded by ashik", font=title2, fill=ACCENT + (255,))
    draw.text(
        (x, 318),
        "Original by Posy  ·  Improved by wrinkdater  ·  Upgraded by ashik",
        font=sub,
        fill=(188, 198, 210, 255),
    )

    # signature cursor tiles along the bottom
    tiles = [
        ("default", "pointer"),
        ("default", "hand"),
        ("default", "busy"),
        ("black", "pointer"),
        ("mono", "pointer"),
        ("mono-black", "pointer"),
        ("strokeless", "pointer"),
        ("strokeless", "pin"),
        ("default-left", "pointer"),
        ("black", "hand"),
        ("default", "person"),
        ("mono-black-point-outside", "pointer"),
    ]
    tile = 118
    gap = 16
    total_w = len(tiles) * tile + (len(tiles) - 1) * gap
    start_x = (W - total_w) // 2
    y = H - tile - 32
    for i, (theme, role) in enumerate(tiles):
        p = ROOT / "sources" / "upgraded" / theme / f"{role}.cur"
        if not p.exists():
            p = ROOT / "sources" / "upgraded" / theme / f"{role}.ani"
        tx = start_x + i * (tile + gap)
        draw.rounded_rectangle(
            [tx, y, tx + tile, y + tile], radius=18, fill=(255, 255, 255, 255)
        )
        im = largest_frame(p).copy()
        bbox = im.getbbox()
        if bbox:
            im = im.crop(bbox)
        im.thumbnail((tile - 24, tile - 24), Image.LANCZOS)
        canvas.alpha_composite(
            im, (tx + (tile - im.width) // 2, y + (tile - im.height) // 2)
        )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(OUT)
    print(f"wrote {OUT.relative_to(ROOT)} ({W}x{H})")


if __name__ == "__main__":
    main()
