#!/usr/bin/env python3
"""Build Linux cursor theme archives from sources/.

Flavors:
  original            Posy v1.5 pristine artwork, original sizes
  original-universal  Posy v1.5 artwork, universal DPI ladder
  improved            v1.5 + wrinkdater improvements, original sizes
  improved-universal  improved artwork, universal DPI ladder

Outputs (dist/):
  posys-<flavor>-linux-<version>.tar.xz                all themes + extras + install.sh
  posys-<flavor>-linux-<theme>-<version>.tar.xz        single theme + install.sh
  posys-<edition>-extras-linux-<version>.tar.xz        extras override pack
"""

import argparse
import io
import os
import shutil
import struct
import sys
import tarfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cursorlib import parse_ani, parse_cur, decode_frame, write_xcursor  # noqa: E402
from PIL import Image  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent

# role -> (linux canonical name, aliases)
ROLE_LINUX = {
    "pointer": ("left_ptr", ["default", "arrow", "top_left_arrow"]),
    "help": ("question_arrow", ["help", "whats_this", "D965494"]),
    "working": ("left_ptr_watch", ["progress", "half-busy", "3ECB610"]),
    "busy": ("watch", ["wait", "0426C0D"]),
    "beam": ("xterm", ["text", "ibeam", "v_beam"]),
    "forbidden": ("crossed_circle", ["not-allowed", "03B6E0F"]),
    "hand": ("hand2", ["hand1", "pointer", "pointing_hand"]),
    "pen": ("pencil", ["draft", "stylus"]),
    "alt": ("context-menu", ["menu", "right_ptr"]),
    "precise": ("crosshair", ["cross", "tcross", "precise"]),
    "move": ("fleur", ["move", "all-scroll", "4498F0E"]),
    "vertical": (
        "sb_v_double_arrow",
        ["n-resize", "s-resize", "v_double_arrow", "ns-resize"],
    ),
    "horizontal": (
        "sb_h_double_arrow",
        ["e-resize", "w-resize", "h_double_arrow", "ew-resize"],
    ),
    "diag-nesw": ("size_bdiag", ["ne-resize", "sw-resize", "nesw-resize", "FCF1C00"]),
    "diag-nwse": ("size_fdiag", ["nw-resize", "se-resize", "nwse-resize", "C7088F0"]),
    "pin": ("pin", ["waypoint"]),
    "person": ("alias", ["link", "3085A0E"]),
}
ANIMATED_ROLES = {"working", "busy"}
STATIC_LADDER = [16, 20, 24, 32, 40, 48, 56, 64, 72, 80, 96, 112, 128, 160, 192, 256]
ANIM_LADDER = [16, 20, 24, 32, 40, 48, 56, 64, 72, 80, 96, 112, 128]

# slug -> (display name, is_bucket_scheme)
THEMES = {
    "default": ("Default", False),
    "black": ("Black", False),
    "mono": ("Mono", False),
    "mono-black": ("Mono Black", False),
    "strokeless": ("Strokeless", False),
    "default-left": ("Default Left by Neil Munck", False),
    "black-point-outside": ("Black Point Outside", False),
    "mono-black-point-outside": ("Mono Black Point Outside", False),
    "default-125-175": ("Default for 125&175% scales", True),
    "black-125-175": ("Black for 125&175% scales", True),
    "black-point-outside-125-175": ("Black Point Outside for 125&175% scales", True),
}
FLAVORS = {
    "original": dict(
        src="original",
        version="v1.5.0",
        ladder=False,
        bucket_ok=True,
        display="Posy's Cursor Original",
        themes=[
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
        ],
    ),
    "original-universal": dict(
        src="original",
        version="v1.5.0",
        ladder=True,
        bucket_ok=True,
        display="Posy's Cursor Original Universal",
        themes=[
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
        ],
    ),
    "improved": dict(
        src="improved",
        version="v2.0.0",
        ladder=False,
        bucket_ok=True,
        display="Posy's Cursor Improved by wrinkdater",
        themes=[
            "default",
            "black",
            "mono",
            "mono-black",
            "strokeless",
            "default-left",
            "black-point-outside",
            "mono-black-point-outside",
            "default-125-175",
            "black-125-175",
            "black-point-outside-125-175",
        ],
    ),
    "improved-universal": dict(
        src="improved",
        version="v2.0.0",
        ladder=True,
        bucket_ok=True,
        display="Posy's Cursor Improved by wrinkdater Universal",
        themes=[
            "default",
            "black",
            "mono",
            "mono-black",
            "strokeless",
            "default-left",
            "black-point-outside",
            "mono-black-point-outside",
            "default-125-175",
            "black-125-175",
            "black-point-outside-125-175",
        ],
    ),
    "upgraded": dict(
        src="upgraded",
        version="v2.1.0",
        ladder=False,
        bucket_ok=True,
        display="Posy's Cursor Upgraded by ash",
        themes=[
            "default",
            "black",
            "mono",
            "mono-black",
            "strokeless",
            "default-left",
            "black-point-outside",
            "mono-black-point-outside",
            "default-125-175",
            "black-125-175",
            "black-point-outside-125-175",
        ],
    ),
    "upgraded-universal": dict(
        src="upgraded",
        version="v2.1.0",
        ladder=True,
        bucket_ok=True,
        display="Posy's Cursor Upgraded by ash Universal",
        themes=[
            "default",
            "black",
            "mono",
            "mono-black",
            "strokeless",
            "default-left",
            "black-point-outside",
            "mono-black-point-outside",
            "default-125-175",
            "black-125-175",
            "black-point-outside-125-175",
        ],
    ),
}
# strokeless has no pin/person artwork in either edition (upstream ships none)
MISSING_OK = {"strokeless": {"pin", "person"}}


def scaled_hotspot(master_hot, master_size, target):
    return (
        min(target - 1, max(0, round(master_hot[0] * target / master_size))),
        min(target - 1, max(0, round(master_hot[1] * target / master_size))),
    )


def resize_to(im, size):
    if im.size == (size, size):
        return im
    return im.resize((size, size), Image.LANCZOS)


def load_source_roles(theme_dir):
    roles = {}
    for p in sorted(theme_dir.iterdir()):
        if p.suffix.lower() in (".cur", ".ani"):
            roles[p.stem] = p
    return roles


def legacy_images(path, role):
    """[(image, hotspot, delay)] from a .cur/.ani source file, sizes as-is."""
    data = path.read_bytes()
    if path.suffix.lower() == ".ani":
        frame_curs, rates = parse_ani(data)
        out = []
        for cur_bytes, delay in zip(frame_curs, rates):
            for f in parse_cur(cur_bytes):
                out.append((decode_frame(f), f["hotspot"], delay))
        return out
    return [(decode_frame(f), f["hotspot"], 0) for f in parse_cur(data)]


def universal_images(path, role, flavor_src, theme_slug):
    """Full DPI ladder images for one role file."""
    # Ladder follows file type: animated sources cap at 128 (file size),
    # static .cur sources (incl. strokeless working) get the full ladder.
    ladder = ANIM_LADDER if path.suffix.lower() == ".ani" else STATIC_LADDER
    data = path.read_bytes()
    # vector-rendered frames (validated at build time) take precedence for
    # static roles of the default theme when present.
    vector_dir = ROOT / "sources" / "vectors-rendered" / flavor_src / theme_slug / role
    results = []
    if path.suffix.lower() == ".ani":
        frame_curs, rates = parse_ani(data)
        for idx, (cur_bytes, delay) in enumerate(zip(frame_curs, rates)):
            frames = parse_cur(cur_bytes)
            master = max(frames, key=lambda f: f["size"])
            mimg = decode_frame(master)
            by_size = {f["size"]: f for f in frames}
            for size in ladder:
                if size in by_size:
                    f = by_size[size]
                    results.append((decode_frame(f), f["hotspot"], delay))
                else:
                    results.append(
                        (
                            resize_to(mimg, size),
                            scaled_hotspot(master["hotspot"], master["size"], size),
                            delay,
                        )
                    )
        return results
    frames = parse_cur(data)
    master = max(frames, key=lambda f: f["size"])
    mimg = decode_frame(master)
    by_size = {f["size"]: f for f in frames}
    for size in ladder:
        vfile = vector_dir / f"{size}.png"
        if vfile.exists() and role not in ANIMATED_ROLES:
            vim = Image.open(vfile).convert("RGBA").copy()
            results.append(
                (vim, scaled_hotspot(master["hotspot"], master["size"], size), 0)
            )
        elif size in by_size:
            f = by_size[size]
            results.append((decode_frame(f), f["hotspot"], 0))
        else:
            results.append(
                (
                    resize_to(mimg, size),
                    scaled_hotspot(master["hotspot"], master["size"], size),
                    0,
                )
            )
    return results


def build_theme(src_dir, slug, flavor_name, flavor):
    """Return dict name->bytes (Xcursor) plus symlink map for one theme."""
    theme_dir = src_dir / slug
    files = {}
    links = {}
    display = f"{flavor['display']} — {THEMES[slug][0]}"
    dir_name = f"posy-{flavor_name}-{slug}"
    roles = load_source_roles(theme_dir)
    for role, path in roles.items():
        if role not in ROLE_LINUX:
            continue
        if flavor["ladder"]:
            images = universal_images(path, role, flavor["src"], slug)
        else:
            images = legacy_images(path, role)
        canonical, aliases = ROLE_LINUX[role]
        files[canonical] = write_xcursor(images)
        for alias in aliases:
            links[alias] = canonical
    index_theme = f"[Icon Theme]\nName={display}\nInherits=Adwaita\n".encode()
    return dir_name, display, files, links, index_theme


def add_theme_to_tar(tf, arc_prefix, dir_name, files, links, index_theme):
    base = f"{arc_prefix}{dir_name}"
    ti = tarfile.TarInfo(base + "/index.theme")
    ti.size = len(index_theme)
    ti.mode = 0o644
    tf.addfile(ti, io.BytesIO(index_theme))
    for name, data in sorted(files.items()):
        ti = tarfile.TarInfo(f"{base}/cursors/{name}")
        ti.size = len(data)
        ti.mode = 0o644
        tf.addfile(ti, io.BytesIO(data))
    for name, target in sorted(links.items()):
        ti = tarfile.TarInfo(f"{base}/cursors/{name}")
        ti.type = tarfile.SYMTYPE
        ti.linkname = target
        ti.mode = 0o777
        tf.addfile(ti)


def add_file_to_tar(tf, arcname, data, mode=0o644):
    ti = tarfile.TarInfo(arcname)
    ti.size = len(data)
    ti.mode = mode
    tf.addfile(ti, io.BytesIO(data))


def build_extras_pack(tf, edition, flavor_name, version, src=None, title=None, note=""):
    """Extras override pack: extras/<role>/<variant>/<canonical> + README."""
    src = src or (ROOT / "sources" / "extras" / edition)
    if not src.exists():
        return
    install_sh = (ROOT / "tools" / "install.sh").read_bytes()
    uninstall_sh = (ROOT / "tools" / "uninstall.sh").read_bytes()
    add_file_to_tar(tf, "install.sh", install_sh, 0o755)
    add_file_to_tar(tf, "uninstall.sh", uninstall_sh, 0o755)
    readme = (
        f"Posy's Cursor — {title or edition.capitalize() + ' Extras'} ({version})\n"
        "Single-cursor replacements. Install a theme first (see the theme\n"
        "archives), then run:  ./install.sh --extra <role>/<variant>\n"
        "which copies the replacement over the installed theme's cursor.\n" + note
    ).encode()
    add_file_to_tar(tf, "README.txt", readme)
    for path in sorted(src.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in (".cur", ".ani"):
            continue
        variant = path.stem
        role = path.parent.name  # sources/extras/<edition>/<role>/<variant>.<ext>
        if role not in ROLE_LINUX:
            continue
        canonical, aliases = ROLE_LINUX[role]
        images = legacy_images(path, role)
        data = write_xcursor(images)
        add_file_to_tar(tf, f"extras/{role}/{variant}/{canonical}", data)
        for alias in aliases:
            ti = tarfile.TarInfo(f"extras/{role}/{variant}/{alias}")
            ti.type = tarfile.SYMTYPE
            ti.linkname = canonical
            ti.mode = 0o777
            tf.addfile(ti)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="dist")
    ap.add_argument(
        "--linux-only",
        action="store_true",
        help="build Linux archives only (default builds Linux + Windows)",
    )
    ap.add_argument(
        "--windows-only",
        action="store_true",
        help="build Windows archives only",
    )
    ap.add_argument("--flavors", default="", help="comma list to build subset")
    args = ap.parse_args()
    flavor_filter = [f for f in args.flavors.split(",") if f] or None
    if args.windows_only:
        import build_windows

        build_windows.build_windows(args.out, flavor_filter)
        return
    out = ROOT / args.out
    out.mkdir(parents=True, exist_ok=True)
    install_sh = (ROOT / "tools" / "install.sh").read_bytes()
    uninstall_sh = (ROOT / "tools" / "uninstall.sh").read_bytes()
    wanted = [f for f in FLAVORS if not args.flavors or f in args.flavors.split(",")]
    built = []
    for flavor_name in wanted:
        flavor = FLAVORS[flavor_name]
        src_dir = ROOT / "sources" / flavor["src"]
        version = flavor["version"]
        themes = {}
        for slug in flavor["themes"]:
            if not (src_dir / slug).exists():
                print(
                    f"WARNING: missing source theme {src_dir}/{slug}", file=sys.stderr
                )
                continue
            themes[slug] = build_theme(src_dir, slug, flavor_name, flavor)
        # all-in-one
        arc = out / f"posys-{flavor_name}-linux-{version}.tar.xz"
        with tarfile.open(arc, "w:xz") as tf:
            add_file_to_tar(tf, "install.sh", install_sh, 0o755)
            add_file_to_tar(tf, "uninstall.sh", uninstall_sh, 0o755)
            for slug, (dir_name, _d, files, links, idx) in themes.items():
                add_theme_to_tar(tf, "", dir_name, files, links, idx)
        built.append(arc)
        print("built", arc.name)
        # per-theme
        for slug, (dir_name, _d, files, links, idx) in themes.items():
            arc = out / f"posys-{flavor_name}-linux-{slug}-{version}.tar.xz"
            with tarfile.open(arc, "w:xz") as tf:
                add_file_to_tar(tf, "install.sh", install_sh, 0o755)
                add_file_to_tar(tf, "uninstall.sh", uninstall_sh, 0o755)
                add_theme_to_tar(tf, "", dir_name, files, links, idx)
            built.append(arc)
    # extras packs (one per edition)
    for edition, version in (
        ("original", "v1.5.0"),
        ("improved", "v2.0.0"),
        ("upgraded", "v2.1.0"),
    ):
        if edition not in wanted:
            continue
        arc = out / f"posys-{edition}-extras-linux-{version}.tar.xz"
        with tarfile.open(arc, "w:xz") as tf:
            build_extras_pack(tf, edition, edition, version)
        built.append(arc)
        print("built", arc.name)
    # meme pack: ONE union pack per platform (all editions' variants, deduped).
    # Original's sole variant is byte-identical to Improved's; Upgraded == Improved.
    marc = out / "posys-meme-extras-linux-v2.1.0.tar.xz"
    with tarfile.open(marc, "w:xz") as tf:
        # build via a temp merged view using build_extras_pack on first edition,
        # then append not-yet-seen variants from the others is complex; instead
        # write directly:
        install_sh = (ROOT / "tools" / "install.sh").read_bytes()
        uninstall_sh = (ROOT / "tools" / "uninstall.sh").read_bytes()
        add_file_to_tar(tf, "install.sh", install_sh, 0o755)
        add_file_to_tar(tf, "uninstall.sh", uninstall_sh, 0o755)
        note = (
            "NOTE: this is an opt-in novelty pack (\"wrong finger\" cursors\n"
            "from the upstream/wrinkdater extras). It is intentionally not\n"
            "part of the main extras packs.\n"
        )
        readme = (
            "Posy's Cursor — Meme Extras (opt-in) (v2.1.0)\n"
            "Single-cursor replacements (wrong-finger hand/pin/person).\n"
            "Install a theme first, then run: ./install.sh --extra <role>/<variant>\n"
            + note
        ).encode()
        add_file_to_tar(tf, "README.txt", readme)
        seen = set()
        for edition in ("upgraded", "improved", "original"):
            src = ROOT / "sources" / "extras" / "meme" / edition
            if not src.exists():
                continue
            for path in sorted(src.rglob("*")):
                if not path.is_file() or path.suffix.lower() not in (".cur", ".ani"):
                    continue
                role, variant = path.parent.name, path.stem
                if (role, variant) in seen or role not in ROLE_LINUX:
                    continue
                seen.add((role, variant))
                canonical, aliases = ROLE_LINUX[role]
                data = write_xcursor(legacy_images(path, role))
                add_file_to_tar(tf, f"extras/{role}/{variant}/{canonical}", data)
                for alias in aliases:
                    ti = tarfile.TarInfo(f"extras/{role}/{variant}/{alias}")
                    ti.type = tarfile.SYMTYPE
                    ti.linkname = canonical
                    ti.mode = 0o777
                    tf.addfile(ti)
    built.append(marc)
    print("built", marc.name)
    print(f"linux archives: {len(built)}")
    if not args.linux_only:
        import build_windows

        built += build_windows.build_windows(args.out, flavor_filter)
    print(f"total archives: {len(built)}")


if __name__ == "__main__":
    main()
