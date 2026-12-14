#!/usr/bin/env python3
"""One-off migration: upstream v1.5 zip + wrinkdater tree -> sources/.

Rules are documented in MERGE.md. Run once; output is committed sources.
Vector renders (from Posy's .svg sheet, kept out of the repo) are generated
for the default theme's static roles when they pixel-validate against the
raster frames; validated PNGs are committed under sources/vectors-rendered/.
"""

import argparse
import hashlib
import io
import struct
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cursorlib import parse_ani, parse_cur, decode_frame, write_cur, write_ani  # noqa: E402
from PIL import Image  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent

UP_SCHEMES = {
    "Posy's Cursor": "default",
    "Posy's Cursor Black": "black",
    "Posy's Cursor Mono": "mono",
    "Posy's Cursor Mono Black": "mono-black",
    "Posy's Cursor Strokeless": "strokeless",
    "Posy's Cursor for 125 and 175 percent": "default-125-175",
    "Posy's Cursor Black for 125 and 175 percent": "black-125-175",
    "Posy's Cursor Black Point Outside": "black-point-outside",
    "Posy's Cursor Black Point Outside for 125 and 175 percent": "black-point-outside-125-175",
    "Posy's Cursor Left by Neil Munck": "default-left",
}
REPO_SCHEMES = {
    "default": "Default",
    "black": "Black",
    "mono": "Mono",
    "mono-black": "Mono Black",
    "default-125-175": "Default for 125&175% scales",
    "black-125-175": "Black for 125&175% scales",
    "default-left": "Default Left by Neil Munck",
    "black-point-outside": "Black Point Outside",
    "mono-black-point-outside": "Mono Black Point Outside",
}


def role_of(fn):
    s = fn.lower()
    for k, role in [
        ("background", "working"),
        ("wait", "busy"),
        ("nesw", "diag-nesw"),
        ("nwse", "diag-nwse"),
    ]:
        if k in s:
            return role
    if "size ns" in s:
        return "vertical"
    if "size ew" in s:
        return "horizontal"
    if "strokeless cross" in s:
        return "forbidden"
    for k, role in [
        ("beam", "beam"),
        ("forbidden", "forbidden"),
        ("precise", "precise"),
        ("help", "help"),
        ("person", "person"),
        ("pin", "pin"),
        ("pen", "pen"),
        ("hand", "hand"),
        ("link", "hand"),
        ("move", "move"),
        ("alt", "alt"),
    ]:
        if k in s:
            return role
    return "pointer"


def ext_of(data, name):
    return ".ani" if name.lower().endswith(".ani") else ".cur"


def classify(rdata, udata, role):
    if hashlib.md5(rdata).digest() == hashlib.md5(udata).digest():
        return "identical", 0
    if role in ("working", "busy"):
        rf, _ = parse_ani(rdata)
        uf, _ = parse_ani(udata)
        if len(rf) != len(uf):
            return "anim-framecount-diff", 0
        total = 0
        hot = True
        for a, b in zip(rf, uf):
            af = {x["size"]: x for x in parse_cur(a)}
            bf = {x["size"]: x for x in parse_cur(b)}
            big = max(set(af) & set(bf))
            total += visible_diff(decode_frame(af[big]), decode_frame(bf[big]))
            if af[big]["hotspot"] != bf[big]["hotspot"]:
                hot = False
        if total == 0:
            return ("identical-visible" if hot else "hotspot-only"), 0
        return "visible-pixel-diff", total
    rf = {f["size"]: f for f in parse_cur(rdata)}
    uf = {f["size"]: f for f in parse_cur(udata)}
    if set(rf) != set(uf):
        return "size-set-diff", 0
    total = sum(visible_diff(decode_frame(rf[s]), decode_frame(uf[s])) for s in rf)
    hot = all(rf[s]["hotspot"] == uf[s]["hotspot"] for s in rf)
    if total == 0:
        return ("identical-visible" if hot else "hotspot-only"), 0
    return "visible-pixel-diff", total


def visible_diff(a, b):
    ba, bb = a.tobytes(), b.tobytes()
    n = 0
    for i in range(0, len(ba), 4):
        if (ba[i + 3] > 0 or bb[i + 3] > 0) and ba[i : i + 4] != bb[i : i + 4]:
            n += 1
    return n


def rebuild_hotspot(up_data, repo_data, role):
    """Upstream pixels + wrinkdater hotspots -> new .cur/.ani bytes."""
    if role in ("working", "busy"):
        uf, rates = parse_ani(up_data)
        rf, _ = parse_ani(repo_data)
        out_frames = []
        for a, b in zip(uf, rf):
            u_frames = parse_cur(a)
            r_hot = {x["size"]: x["hotspot"] for x in parse_cur(b)}
            imgs = [
                (decode_frame(f), r_hot.get(f["size"], f["hotspot"])) for f in u_frames
            ]
            out_frames.append(write_cur(imgs))
        return write_ani(out_frames, rates)
    uf = parse_cur(up_data)
    r_hot = {x["size"]: x["hotspot"] for x in parse_cur(repo_data)}
    imgs = [(decode_frame(f), r_hot.get(f["size"], f["hotspot"])) for f in uf]
    return write_cur(imgs)


def slugify(name):
    import re

    s = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip", default="")
    ap.add_argument("--svg", default="")
    args = ap.parse_args()
    zip_path = args.zip or str(ROOT / "All Posy's Cursors 1.5.zip")
    if not Path(zip_path).exists():
        zip_path = "/tmp/opencode/work/upstream-1.5.zip"
    zf = zipfile.ZipFile(zip_path)
    log = []

    # --- load both trees by (slug, role) ---
    upstream = {}  # slug -> {role: (filename, bytes)}
    for uscheme, slug in UP_SCHEMES.items():
        d = {}
        for n in zf.namelist():
            if n.startswith(uscheme + "/") and n.lower().endswith((".cur", ".ani")):
                fn = n.split("/", 1)[1]
                d.setdefault(role_of(fn), (fn, zf.read(n)))
        upstream[slug] = d
    repo = {}
    for slug, rname in REPO_SCHEMES.items():
        d = {}
        for p in (ROOT / "windows" / rname).iterdir():
            if p.suffix.lower() in (".cur", ".ani"):
                d.setdefault(role_of(p.name), (p.name, p.read_bytes()))
        repo[slug] = d

    # --- sources/original: upstream as-is ---
    for slug, roles in upstream.items():
        outdir = ROOT / "sources" / "original" / slug
        outdir.mkdir(parents=True, exist_ok=True)
        for role, (fn, data) in roles.items():
            (outdir / f"{role}{ext_of(data, fn)}").write_bytes(data)

    # --- sources/improved: merged per MERGE.md rules ---
    improved_extras_hashes = set()

    def add_improved_extra(role, variant, data, ext):
        h = hashlib.md5(data).hexdigest()
        if h in improved_extras_hashes:
            return
        improved_extras_hashes.add(h)
        d = ROOT / "sources" / "extras" / "improved" / role
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{variant}{ext}").write_bytes(data)

    for slug in set(upstream) | set(repo):
        outdir = ROOT / "sources" / "improved" / slug
        outdir.mkdir(parents=True, exist_ok=True)
        U = upstream.get(slug, {})
        R = repo.get(slug, {})
        for role in sorted(set(U) | set(R)):
            if role not in U:
                fn, data = R[role]
                (outdir / f"{role}{ext_of(data, fn)}").write_bytes(data)
                log.append(f"{slug}/{role}: wrinkdater-only -> improved")
                continue
            if role not in R:
                fn, data = U[role]
                (outdir / f"{role}{ext_of(data, fn)}").write_bytes(data)
                log.append(f"{slug}/{role}: upstream-only -> improved")
                continue
            ufn, udata = U[role]
            rfn, rdata = R[role]
            cls, n = classify(rdata, udata, role)
            if cls in ("identical", "identical-visible"):
                chosen = udata
            elif cls == "hotspot-only":
                chosen = rebuild_hotspot(udata, rdata, role)
            elif role in ("beam", "precise"):
                chosen = udata  # upstream v1.5 replacement wins
                add_improved_extra(
                    role, f"{role}-wrinkdater-{slug}", rdata, ext_of(rdata, rfn)
                )
            else:  # visible-pixel-diff: wrinkdater wins, preserve upstream
                chosen = rdata
                add_improved_extra(
                    role, f"{role}-upstream-{slug}", udata, ext_of(udata, ufn)
                )
            (outdir / f"{role}{ext_of(chosen, ufn)}").write_bytes(chosen)
            log.append(f"{slug}/{role}: {cls} -> improved")
    # improved-only scheme mono-black-point-outside handled by loop (repo-only roles)
    # BPO-125 improved: add pin/person from wrinkdater Black125 (scaled variants)
    if "black-125-175" in repo:
        for role in ("pin", "person"):
            if role in repo["black-125-175"]:
                fn, data = repo["black-125-175"][role]
                (
                    ROOT
                    / "sources"
                    / "improved"
                    / "black-point-outside-125-175"
                    / f"{role}.cur"
                ).write_bytes(data)
                log.append(
                    f"black-point-outside-125-175/{role}: from Black125 wrinkdater"
                )

    # --- extras/original from upstream extras folder ---
    orig_extras_hashes = set()

    def add_original_extra(role, variant, data, ext):
        h = hashlib.md5(data).hexdigest()
        if h in orig_extras_hashes:
            return
        orig_extras_hashes.add(h)
        d = ROOT / "sources" / "extras" / "original" / role
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{variant}{ext}").write_bytes(data)

    extra_name_map = [
        ("Posy beam old.cur", "beam", "beam-old"),
        ("Posy beam Free Center.cur", "beam", "beam-free-center"),
        ("Posy precise old.cur", "precise", "precise-old"),
        ("Posy precise v2.cur", "precise", "precise-v2"),
        ("Posy hand light skin.cur", "hand", "hand-light-skin"),
        ("Posy hand medium skin.cur", "hand", "hand-medium-skin"),
        ("Posy hand dark skin.cur", "hand", "hand-dark-skin"),
        ("Posy hand wrong finger.cur", "hand", "hand-wrong-finger"),
        ("Posy Black hand.cur", "hand", "hand-black"),
        ("Posy Black move.cur", "move", "move-black"),
        ("Posy NoTail.cur", "pointer", "pointer-notail"),
        ("Posy Pin.cur", "pin", "pin-default"),
        ("Posy mono pin.cur", "pin", "pin-mono"),
        ("Posy person.cur", "person", "person-default"),
        ("Posy mono person.cur", "person", "person-mono"),
    ]
    for fname, role, variant in extra_name_map:
        key = f"Posy's Cursor extras/{fname}"
        if key in zf.namelist():
            add_original_extra(role, variant, zf.read(key), ".cur")
    for n in zf.namelist():
        if n.startswith(
            "Posy's Cursor extras/Max 128 versions/"
        ) and n.lower().endswith(".ani"):
            fn = n.split("/")[-1]
            role = "working" if "background" in fn.lower() else "busy"
            variant = slugify(Path(fn).stem.replace("Posy", "posy").strip())
            add_original_extra(role, f"max128-{variant}", zf.read(n), ".ani")
            add_improved_extra(role, f"max128-{variant}", zf.read(n), ".ani")

    # --- extras/improved from wrinkdater Extras ---
    w_extra = ROOT / "windows" / "Extras"

    def wadd(role, variant, path):
        add_improved_extra(role, variant, path.read_bytes(), path.suffix.lower())

    tailed = w_extra / "Tailed pointer"
    if tailed.exists():
        for p in sorted(tailed.iterdir()):
            if p.suffix.lower() == ".cur":
                v = slugify(p.stem.replace("Posy", ""))
                wadd("pointer", f"pointer-tailed-{v}", p)
    beam_map = {
        "Free Center": "beam-free-center",
        "Free Center Negative": "beam-free-center-negative",
        "Negative": "beam-negative",
        "Unintrusive": "beam-unintrusive",
        "Unintrusive Negative": "beam-unintrusive-negative",
    }
    for sub, variant in beam_map.items():
        p = w_extra / "beam" / sub / "Posy beam.cur"
        if p.exists():
            wadd("beam", variant, p)
    prec_map = {
        "v2": "precise-v2-wrinkdater",
        "Negative": "precise-negative",
        "v2 Negative": "precise-v2-negative",
    }
    for sub, variant in prec_map.items():
        p = w_extra / "precise" / sub / "Posy precise.cur"
        if p.exists():
            wadd("precise", variant, p)
    # wrong finger hand
    for pth, variant in [
        (w_extra / "link/Wrong Finger/Posy hand.cur", "hand-wrong-finger"),
        (w_extra / "link/Wrong Finger/Left/Posy hand.cur", "hand-wrong-finger-left"),
        (
            w_extra / "link/Black Wrong Finger/Posy Black hand.cur",
            "hand-wrong-finger-black",
        ),
    ]:
        if pth.exists():
            wadd("hand", variant, pth)
    # wrong finger pin/person per scheme
    for role in ("pin", "person"):
        base = w_extra / role
        if base.exists():
            for sub in sorted(base.iterdir()):
                if sub.is_dir():
                    files = [p for p in sub.iterdir() if p.suffix.lower() == ".cur"]
                    if files:
                        v = f"{role}-wrong-finger-" + slugify(
                            sub.name.replace("Wrong Finger for ", "")
                        )
                        wadd(role, v, files[0])
    # Max-128 zip (wrinkdater) - dedup by hash against upstream set
    wz = w_extra / "Max 128 versions for animated cursors.zip"
    if wz.exists():
        with zipfile.ZipFile(wz) as wzip:
            for n in wzip.namelist():
                if n.lower().endswith(".ani"):
                    fn = Path(n).name
                    role = "working" if "background" in fn.lower() else "busy"
                    variant = "max128-" + slugify(
                        Path(fn).stem.replace("Posy", "posy").strip()
                    )
                    add_improved_extra(role, variant, wzip.read(n), ".ani")

    # --- vector renders for default theme static roles (validated) ---
    svg_path = args.svg or "/tmp/opencode/work/posys-cursors-vectors-v4-svg.svg"
    if Path(svg_path).exists():
        render_vectors(Path(svg_path), log)

    print("\n".join(log))
    print(
        f"TOTALS: extras original={len(orig_extras_hashes)} improved={len(improved_extras_hashes)}"
    )


VECTOR_ROLES = [
    "pointer",
    "busy",
    "beam",
    "hand",
    "help",
    "precise",
    "forbidden",
    "move",
]


def render_vectors(svg_path, log):
    import cairosvg

    scale = 4
    png = cairosvg.svg2png(
        url=str(svg_path), scale=scale, background_color="transparent"
    )
    sheet = Image.open(io.BytesIO(png)).convert("RGBA")
    W, H = sheet.size
    cols, rows = 4, 2
    cell_w, cell_h = W // cols, H // rows
    by_role_glyph = {}
    for idx, role in enumerate(VECTOR_ROLES):
        r, c = divmod(idx, cols)
        cell = sheet.crop((c * cell_w, r * cell_h, (c + 1) * cell_w, (r + 1) * cell_h))
        bbox = cell.getbbox()
        if bbox:
            by_role_glyph[role] = cell.crop(bbox)
    ladder = [16, 20, 24, 32, 40, 48, 56, 64, 72, 80, 96, 112, 128, 160, 192, 256]
    for src in ("original", "improved"):
        theme = ROOT / "sources" / src / "default"
        if not theme.exists():
            continue
        for role, glyph in by_role_glyph.items():
            if role in ("busy", "working"):
                continue
            srcfile = theme / f"{role}.cur"
            if not srcfile.exists():
                continue
            frames = parse_cur(srcfile.read_bytes())
            master = max(frames, key=lambda f: f["size"])
            mimg = decode_frame(master)
            # validate: align glyph bbox onto raster bbox, then compare
            rbbox = mimg.getbbox()
            cand = place_by_bbox(glyph, rbbox, master["size"])
            diff = visible_diff(cand, mimg)
            union = visible_count(cand) + visible_count(mimg)
            ratio = diff / union if union else 1.0
            log.append(
                f"vector {src}/default/{role}: diff-ratio={ratio:.2f} "
                f"{'ACCEPT' if ratio <= 0.35 else 'REJECT'}"
            )
            if ratio > 0.35:
                continue
            outdir = ROOT / "sources" / "vectors-rendered" / src / "default" / role
            outdir.mkdir(parents=True, exist_ok=True)
            for size in ladder:
                tb = tuple(round(v * size / master["size"]) for v in rbbox)
                place_by_bbox(glyph, tb, size).save(outdir / f"{size}.png")


def place_by_bbox(glyph, bbox, size):
    x0, y0, x1, y1 = bbox
    bw, bh = max(1, x1 - x0), max(1, y1 - y0)
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    fitted = glyph.resize((bw, bh), Image.LANCZOS)
    canvas.alpha_composite(fitted, (x0, y0))
    return canvas


def visible_count(im):
    return sum(1 for p in im.getdata() if p[3] > 0)


if __name__ == "__main__":
    main()
