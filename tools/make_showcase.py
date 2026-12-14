#!/usr/bin/env python3
"""Generate labeled preview grids for the improved cursor themes.

For each theme, decodes the largest frame of every role cursor (the
first frame, largest size, for animated .ani roles) from
sources/improved/<theme>/ via cursorlib, composites it on a white
rounded-rectangle cell with the role name under it, and writes
docs/showcase/generated/<theme>.png.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cursorlib import decode_frame, parse_ani, parse_cur  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT / "sources" / "improved"
OUT_DIR = ROOT / "docs" / "showcase" / "generated"

THEMES = [
    "default",
    "black",
    "mono",
    "mono-black",
    "strokeless",
    "default-left",
    "black-point-outside",
    "mono-black-point-outside",
]

# Display order for the grid; roles with no file in a theme are skipped.
ROLE_ORDER = [
    "pointer",
    "help",
    "working",
    "busy",
    "beam",
    "forbidden",
    "hand",
    "precise",
    "move",
    "vertical",
    "horizontal",
    "diag-nesw",
    "diag-nwse",
    "alt",
    "pen",
    "pin",
    "person",
]

COLS = 6
CELL_W = 152
CELL_H = 168
CURSOR_BOX = 128
LABEL_H = 20
GAP = 10
MARGIN = 16
TITLE_H = 24
CANVAS_BG = (238, 238, 238)
CELL_BG = (255, 255, 255)
CELL_RADIUS = 12
LABEL_COLOR = (30, 30, 30)


def load_role_image(path):
    """Largest frame of a .cur file; largest of the first frame for .ani."""
    data = path.read_bytes()
    if path.suffix.lower() == ".ani":
        frame_curs, _rates = parse_ani(data)
        if not frame_curs:
            raise ValueError(f"no frames in {path}")
        frames = parse_cur(frame_curs[0])
    else:
        frames = parse_cur(data)
    master = max(frames, key=lambda f: f["width"] * f["height"])
    return decode_frame(master)


def find_role_file(theme_dir, role):
    for ext in (".cur", ".ani"):
        candidate = theme_dir / f"{role}{ext}"
        if candidate.is_file():
            return candidate
    return None


def make_grid(theme, theme_dir, cells=None):
    if cells is None:
        cells = []
        for role in ROLE_ORDER:
            path = find_role_file(theme_dir, role)
            if path is None:
                continue
            cells.append((role, load_role_image(path)))
    if not cells:
        raise ValueError(f"no role cursors found in {theme_dir}")

    font = ImageFont.load_default()
    rows = math.ceil(len(cells) / COLS)
    width = MARGIN * 2 + COLS * CELL_W + (COLS - 1) * GAP
    height = MARGIN + TITLE_H + rows * CELL_H + (rows - 1) * GAP + MARGIN
    canvas = Image.new("RGB", (width, height), CANVAS_BG)
    draw = ImageDraw.Draw(canvas)

    title_w = draw.textlength(theme, font=font)
    draw.text(((width - title_w) / 2, MARGIN), theme, font=font, fill=LABEL_COLOR)

    top = MARGIN + TITLE_H
    for index, (role, frame) in enumerate(cells):
        col, row = index % COLS, index // COLS
        x = MARGIN + col * (CELL_W + GAP)
        y = top + row * (CELL_H + GAP)
        draw.rounded_rectangle(
            [x, y, x + CELL_W, y + CELL_H], radius=CELL_RADIUS, fill=CELL_BG
        )

        # Composite the (thumbnail-sized) frame on a white tile in the cell.
        thumb = frame.convert("RGBA").copy()
        thumb.thumbnail((CURSOR_BOX, CURSOR_BOX), Image.LANCZOS)
        tile = Image.new("RGBA", (CURSOR_BOX, CURSOR_BOX), CELL_BG + (255,))
        tile.alpha_composite(
            thumb,
            ((CURSOR_BOX - thumb.width) // 2, (CURSOR_BOX - thumb.height) // 2),
        )
        tile_x = x + (CELL_W - CURSOR_BOX) // 2
        tile_y = y + (CELL_H - LABEL_H - CURSOR_BOX) // 2
        canvas.paste(tile.convert("RGB"), (tile_x, tile_y))

        label_font = font
        if draw.textlength(role, font=font) > CELL_W - 10:
            try:
                label_font = ImageFont.load_default(size=10)
            except TypeError:
                label_font = font
        label_w = draw.textlength(role, font=label_font)
        label_x = x + (CELL_W - label_w) / 2
        label_y = y + CELL_H - LABEL_H - 4
        draw.text((label_x, label_y), role, font=label_font, fill=LABEL_COLOR)

    return canvas


def make_meme_grids():
    """Opt-in 'wrong finger' novelty previews: meme-<edition>.png."""
    meme_root = ROOT / "sources" / "extras" / "meme"
    for edition in ("original", "improved", "upgraded"):
        base = meme_root / edition
        if not base.is_dir():
            continue
        cells = []
        for role_dir in sorted(p for p in base.iterdir() if p.is_dir()):
            for p in sorted(role_dir.glob("*.cur")):
                label = p.stem
                prefix = role_dir.name + "-"
                if label.startswith(prefix):
                    label = label[len(prefix) :]
                cells.append((f"{role_dir.name}: {label}", load_role_image(p)))
        if not cells:
            continue
        # individual per-variant thumbs for README replacement tables
        thumb_dir = OUT_DIR / "meme"
        thumb_dir.mkdir(parents=True, exist_ok=True)
        for label, frame in cells:
            role = label.split(":")[0].strip()
            tile = Image.new("RGB", (160, 160), CELL_BG)
            thumb = frame.convert("RGBA").copy()
            thumb.thumbnail((140, 140), Image.LANCZOS)
            bg = Image.new("RGBA", (160, 160), CELL_BG + (255,))
            bg.alpha_composite(thumb, ((160 - thumb.width) // 2, (160 - thumb.height) // 2))
            bg.convert("RGB").save(thumb_dir / f"{edition}-{label.replace(': ', '-').replace('/', '-')}.png")
        image = make_grid(f"meme-{edition} (opt-in)", base, cells=cells)
        out_path = OUT_DIR / f"meme-{edition}.png"
        image.save(out_path)
        print(f"wrote {out_path.relative_to(ROOT)} ({image.width}x{image.height})")


ORIGINAL_THEMES = [
    "default",
    "black",
    "mono",
    "mono-black",
    "strokeless",
    "default-left",
    "black-point-outside",
    "default-125-175",
    "black-125-175",
    "black-point-outside-125-175",
]


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    make_meme_grids()
    for theme in ORIGINAL_THEMES:
        theme_dir = ROOT / "sources" / "original" / theme
        if not theme_dir.is_dir():
            print(f"WARNING: missing theme dir {theme_dir}", file=sys.stderr)
            continue
        image = make_grid(f"original-{theme}", theme_dir)
        out_path = OUT_DIR / f"original-{theme}.png"
        image.save(out_path)
        print(f"wrote {out_path.relative_to(ROOT)} ({image.width}x{image.height})")
    for theme in THEMES + [
        "default-125-175",
        "black-125-175",
        "black-point-outside-125-175",
    ]:
        theme_dir = ROOT / "sources" / "upgraded" / theme
        if not theme_dir.is_dir():
            print(f"WARNING: missing theme dir {theme_dir}", file=sys.stderr)
            continue
        image = make_grid(f"upgraded-{theme}", theme_dir)
        out_path = OUT_DIR / f"upgraded-{theme}.png"
        image.save(out_path)
        print(f"wrote {out_path.relative_to(ROOT)} ({image.width}x{image.height})")
    for theme in THEMES + ["default-125-175", "black-125-175", "black-point-outside-125-175"]:
        theme_dir = SRC_DIR / theme
        if not theme_dir.is_dir():
            print(f"WARNING: missing theme dir {theme_dir}", file=sys.stderr)
            continue
        image = make_grid(theme, theme_dir)
        out_path = OUT_DIR / f"{theme}.png"
        image.save(out_path)
        print(f"wrote {out_path.relative_to(ROOT)} ({image.width}x{image.height})")


if __name__ == "__main__":
    main()
