#!/usr/bin/env python3
"""Build Windows .cur/.ani theme archives (zips) from sources/.

Mirrors the Linux flavors in build.py:
  original / original-universal / improved / improved-universal
Legacy flavors copy source bytes as-is (BMP frames, XP-compatible).
Universal flavors rebuild every file with the full DPI ladder
(PNG-compressed frames >=192px, BMP below), reusing build.py's
universal_images() ladder engine.
"""

import io
import re
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build as B  # noqa: E402
from cursorlib import parse_ani, write_ani, write_cur  # noqa: E402
import windows_names as WN  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent

# wrinkdater .inf [Scheme.Reg] variable order (pointer, help, work, busy,
# cross, Text, Hand, unavailable, Vert, Horz, Dgn1, Dgn2, move, alternate,
# link[, pin, person]) -> role whose file fills the variable.
SCHEME_ORDER = [
    ("pointer", "pointer"),
    ("help", "help"),
    ("work", "working"),
    ("busy", "busy"),
    ("cross", "precise"),
    ("Text", "beam"),
    ("Hand", "pen"),
    ("unavailable", "forbidden"),
    ("Vert", "vertical"),
    ("Horz", "horizontal"),
    ("Dgn1", "diag-nwse"),
    ("Dgn2", "diag-nesw"),
    ("move", "move"),
    ("alternate", "alt"),
    ("link", "hand"),
    ("pin", "pin"),
    ("person", "person"),
]
COPY_ORDER = [
    "pointer",
    "help",
    "working",
    "busy",
    "beam",
    "forbidden",
    "vertical",
    "horizontal",
    "diag-nwse",
    "diag-nesw",
    "move",
    "hand",
    "precise",
    "pen",
    "alt",
    "pin",
    "person",
]


def universal_file_bytes(path, role, edition, slug):
    images = B.universal_images(path, role, edition, slug)
    if path.suffix.lower() == ".ani":
        _frames, rates = parse_ani(path.read_bytes())
        per = len(B.ANIM_LADDER)
        frame_curs = []
        for i in range(len(images) // per):
            group = images[i * per : (i + 1) * per]
            frame_curs.append(write_cur([(im, hot) for im, hot, _d in group]))
        return write_ani(frame_curs, rates)
    return write_cur([(im, hot) for im, hot, _d in images])


def _replace_scheme_strings(inf_bytes, scheme_name=None, cur_dir=None):
    txt = inf_bytes.decode("cp1252")
    if scheme_name:
        txt = re.sub(
            r'(SCHEME_NAME\s*=\s*")[^"]*(")',
            lambda m: m.group(1) + scheme_name + m.group(2),
            txt,
        )
    if cur_dir:
        txt = re.sub(
            r'(CUR_DIR\s*=\s*")[^"]*(")',
            lambda m: m.group(1) + cur_dir + m.group(2),
            txt,
        )
    return txt.encode("cp1252")


def improved_inf(slug, names, universal=False, schemes=None):
    schemes = schemes or WN.IMPROVED_SCHEMES
    scheme = schemes[slug]
    scheme_name = scheme["SCHEME_NAME"] + (" (Universal DPI)" if universal else "")
    cur_dir = scheme["CUR_DIR"] + (" (Universal DPI)" if universal else "")
    if slug == "strokeless":
        # No wrinkdater strokeless exists; adapt upstream strokeless inf.
        tmpl = (
            ROOT / "sources" / "original" / "strokeless" / "_install.inf"
        ).read_bytes()
        return _replace_scheme_strings(tmpl, scheme_name, cur_dir)
    roles_present = [r for r in names]
    scheme_vars = [v for v, r in SCHEME_ORDER if r in roles_present]
    scheme_string = ",".join(f"%10%\\%CUR_DIR%\\%{v}%" for v in scheme_vars)
    wreg = (
        'HKCU,"Control Panel\\Cursors",,0x00020000,"%SCHEME_NAME%"\n'
        'HKCU,"Control Panel\\Cursors",AppStarting,0x00020000,"%10%\\%CUR_DIR%\\%work%"\n'
        'HKCU,"Control Panel\\Cursors",Arrow,0x00020000,"%10%\\%CUR_DIR%\\%pointer%"\n'
        'HKCU,"Control Panel\\Cursors",crosshair,0x00020000,"%10%\\%CUR_DIR%\\%cross%"\n'
        'HKCU,"Control Panel\\Cursors",precisionhair,0x00020000,"%10%\\%CUR_DIR%\\%cross%"\n'
        'HKCU,"Control Panel\\Cursors",Hand,0x00020000,"%10%\\%CUR_DIR%\\%link%"\n'
        'HKCU,"Control Panel\\Cursors",Help,0x00020000,"%10%\\%CUR_DIR%\\%help%"\n'
        'HKCU,"Control Panel\\Cursors",IBeam,0x00020000,"%10%\\%CUR_DIR%\\%Text%"\n'
        'HKCU,"Control Panel\\Cursors",No,0x00020000,"%10%\\%CUR_DIR%\\%unavailable%"\n'
        'HKCU,"Control Panel\\Cursors",NWPen,0x00020000,"%10%\\%CUR_DIR%\\%hand%"\n'
        'HKCU,"Control Panel\\Cursors",SizeAll,0x00020000,"%10%\\%CUR_DIR%\\%move%"\n'
        'HKCU,"Control Panel\\Cursors",SizeNESW,0x00020000,"%10%\\%CUR_DIR%\\%Dgn2%"\n'
        'HKCU,"Control Panel\\Cursors",SizeNS,0x00020000,"%10%\\%CUR_DIR%\\%vert%"\n'
        'HKCU,"Control Panel\\Cursors",SizeNWSE,0x00020000,"%10%\\%CUR_DIR%\\%Dgn1%"\n'
        'HKCU,"Control Panel\\Cursors",SizeWE,0x00020000,"%10%\\%CUR_DIR%\\%horz%"\n'
        'HKCU,"Control Panel\\Cursors",UpArrow,0x00020000,"%10%\\%CUR_DIR%\\%alternate%"\n'
        'HKCU,"Control Panel\\Cursors",Wait,0x00020000,"%10%\\%CUR_DIR%\\%busy%"\n'
    )
    if "pin" in roles_present:
        wreg += 'HKCU,"Control Panel\\Cursors",Person,0x00020000,"%10%\\%CUR_DIR%\\%person%"\n'
        wreg += (
            'HKCU,"Control Panel\\Cursors",Pin,0x00020000,"%10%\\%CUR_DIR%\\%pin%"\n'
        )
    wreg += 'HKLM,"SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Runonce\\Setup\\","",,"rundll32.exe shell32.dll,Control_RunDLL main.cpl @0,1"\n'
    copy_files = "\n".join(names[r] for r in COPY_ORDER if r in roles_present)
    strings = "\n".join(
        f'{v:<12} = "{names[r]}"' for v, r in SCHEME_ORDER if r in roles_present
    )
    txt = (
        f"; {scheme_name}\r\n"
        "; Improved lineage by wrinkdater, rebased on upstream Posy v1.5\r\n"
        "; https://github.com/ashik-maybe/posys-cursor-upgraded-by-ash\r\n\r\n"
        '[Version]\r\nsignature="$CHICAGO$"\r\n'
        f"{scheme_name}\r\n\r\n"
        "[DefaultInstall]\r\nCopyFiles = Scheme.Cur, Scheme.Txt\r\nAddReg    = Scheme.Reg,Wreg\r\n\r\n"
        '[DestinationDirs]\r\nScheme.Cur = 10,"%CUR_DIR%"\r\nScheme.Txt = 10,"%CUR_DIR%"\r\n\r\n'
        f'[Scheme.Reg]\r\nHKCU,"Control Panel\\Cursors\\Schemes","%SCHEME_NAME%",,"{scheme_string}"\r\n\r\n'
        f"[Wreg]\r\n{wreg}\r\n"
        f"[Scheme.Cur]\r\n{copy_files}\r\n\r\n"
        "[Scheme.Txt]\r\n\r\n"
        "[Strings]\r\n"
        f'CUR_DIR       = "{cur_dir}"\r\n'
        f'SCHEME_NAME   = "{scheme_name}"\r\n'
        f"{strings}\r\n"
    )
    return txt.encode("cp1252")


def info_text(edition, flavor_name, slug):
    display = B.THEMES[slug][0]
    flavor_line = {
        "original": "Posy's original v1.5 artwork, exactly as shipped by Posy.",
        "original-universal": "Posy's original v1.5 artwork, rebuilt with a universal DPI ladder (16-256px) for any screen resolution.",
        "improved": "wrinkdater's Improved lineage rebased onto Posy v1.5 (corrected hotspots/colors, tail-less pointers, pin/person roles).",
        "improved-universal": "wrinkdater's Improved lineage on Posy v1.5, rebuilt with a universal DPI ladder (16-256px) for any screen resolution.",
        "upgraded": "ashik's Upgraded edition: Improved lineage plus updated Left beam/precise and a completed Strokeless set (derived pin/person).",
        "upgraded-universal": "Upgraded edition rebuilt with a universal DPI ladder (16-256px) for any screen resolution.",
    }[flavor_name]
    return (
        f"Posy's Cursor — {display} ({edition})\r\n"
        f"{flavor_line}\r\n\r\n"
        "Original artwork by Posy (Michiel de Boer): http://www.michieldb.nl/other/cursors/\r\n"
        "Improved lineage by wrinkdater. Left-handed mirroring by Neil Munck.\r\n\r\n"
        'To install: right-click "_install.inf" and choose Install, then select\r\n'
        "this scheme in Mouse Pointer settings (Control Panel > Mouse > Pointers).\r\n"
        "You can always install manually, or check the installer yourself in Notepad.\r\n\r\n"
        "I am not responsible if anything happens to software or hardware.\r\n"
        "License: CC BY-NC 4.0 (Attribution-NonCommercial).\r\n"
    ).encode("cp1252")


def assemble_theme(edition, slug, flavor_name, universal):
    src_dir = ROOT / "sources" / edition / slug
    names = (
        WN.ORIGINAL_NAMES
        if edition == "original"
        else WN.UPGRADED_NAMES
        if edition == "upgraded"
        else WN.IMPROVED_NAMES
    )[slug]
    files = {}
    for role, fname in sorted(names.items()):
        src = None
        for ext in (".cur", ".ani"):
            cand = src_dir / f"{role}{ext}"
            if cand.exists():
                src = cand
                break
        if src is None:
            print(f"WARNING: missing {src_dir}/{role}.*", file=sys.stderr)
            continue
        if universal:
            data = universal_file_bytes(src, role, edition, slug)
        else:
            data = src.read_bytes()
        files[fname] = data
    if edition == "original":
        folder = WN.ORIGINAL_FOLDERS[slug]
        inf = (src_dir / "_install.inf").read_bytes()
        if universal:
            folder = folder + " (Universal DPI)"
            txt = inf.decode("cp1252")
            m = re.search(r'SCHEME_NAME\s*=\s*"([^"]*)"', txt)
            m2 = re.search(r'CUR_DIR\s*=\s*"([^"]*)"', txt)
            new_scheme = (m.group(1) + " (Universal DPI)") if m else None
            new_cur = (m2.group(1) + " (Universal DPI)") if m2 else None
            inf = _replace_scheme_strings(inf, new_scheme, new_cur)
    else:
        schemes = WN.UPGRADED_SCHEMES if edition == "upgraded" else WN.IMPROVED_SCHEMES
        scheme = schemes[slug]
        folder = scheme["CUR_DIR"].split("\\")[-1]
        if universal:
            folder = folder + " (Universal DPI)"
        inf = improved_inf(slug, names, universal=universal, schemes=schemes)
    files["_install.inf"] = inf
    files["_info and instructions.txt"] = info_text(edition, flavor_name, slug)
    return folder, files


def add_folder_to_zip(zf, folder, files):
    for name, data in sorted(files.items()):
        zf.writestr(f"{folder}/{name}", data)


def extras_files(base_dir):
    """Yield (arcname, bytes) for Extras/<role>/<variant>/<file>."""
    out = []
    if not base_dir.exists():
        return out
    for path in sorted(base_dir.rglob("*")):
        if path.is_file() and path.suffix.lower() in (".cur", ".ani"):
            role = path.parent.name
            variant = path.stem
            out.append((f"Extras/{role}/{variant}/{path.name}", path.read_bytes()))
    return out


MANUAL_INFO = (
    b"To use an extra cursor, replace the matching cursor file in the\r\n"
    b"installed scheme folder with this file (rename it to the scheme's\r\n"
    b"file name for that role), then reinstall/select the scheme.\r\n"
    b"Extras are organized by role: beam, precise, hand, pin, person,\r\n"
    b"pointer, working, busy, move, alt, pen.\r\n"
)


def build_windows(out_dir, flavors=None):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    built = []
    wanted = [f for f in B.FLAVORS if not flavors or f in flavors]
    for flavor_name in wanted:
        flavor = B.FLAVORS[flavor_name]
        edition = flavor["src"]
        version = flavor["version"]
        universal = flavor["ladder"]
        themes = {}
        print(f"windows {flavor_name}: assembling {len(flavor['themes'])} themes...")
        for slug in flavor["themes"]:
            themes[slug] = assemble_theme(edition, slug, flavor_name, universal)
        # all-in-one
        arc = out / f"posys-{flavor_name}-windows-{version}.zip"
        with zipfile.ZipFile(arc, "w", zipfile.ZIP_DEFLATED) as zf:
            for slug, (folder, files) in themes.items():
                add_folder_to_zip(zf, folder, files)
            for arcname, data in extras_files(ROOT / "sources" / "extras" / edition):
                zf.writestr(arcname, data)
            zf.writestr("Extras/_manual install info.txt", MANUAL_INFO)
        built.append(arc)
        print("built", arc.name)
        for slug, (folder, files) in themes.items():
            arc = out / f"posys-{flavor_name}-windows-{slug}-{version}.zip"
            with zipfile.ZipFile(arc, "w", zipfile.ZIP_DEFLATED) as zf:
                add_folder_to_zip(zf, folder, files)
            built.append(arc)
    # extras packs (windows)
    for edition, version in (
        ("original", "v1.5.0"),
        ("improved", "v2.0.0"),
        ("upgraded", "v2.1.0"),
    ):
        base_flavor = edition
        if (
            flavors
            and base_flavor not in flavors
            and f"{edition}-universal" not in flavors
        ):
            continue
        arc = out / f"posys-{edition}-extras-windows-{version}.zip"
        with zipfile.ZipFile(arc, "w", zipfile.ZIP_DEFLATED) as zf:
            for arcname, data in extras_files(ROOT / "sources" / "extras" / edition):
                zf.writestr(arcname, data)
            zf.writestr("Extras/_manual install info.txt", MANUAL_INFO)
        built.append(arc)
        print("built", arc.name)
        marc = out / f"posys-{edition}-meme-extras-windows-{version}.zip"
        with zipfile.ZipFile(marc, "w", zipfile.ZIP_DEFLATED) as zf:
            # Standalone daily-drivable themes: complete scheme folders with
            # wrong-finger hand/pin/person swapped in (strokeless excluded).
            _names_table = (
                WN.ORIGINAL_NAMES
                if edition == "original"
                else WN.UPGRADED_NAMES
                if edition == "upgraded"
                else WN.IMPROVED_NAMES
            )
            for _slug in B.FLAVORS[edition]["themes"]:
                if _slug == "strokeless":
                    continue
                _folder, _files = assemble_theme(edition, _slug, edition, False)
                _names = _names_table[_slug]
                for _role in ("hand", "pin", "person"):
                    _vp = B.meme_variant_path(edition, _slug, _role)
                    if _vp is not None and _role in _names:
                        _files[_names[_role]] = _vp.read_bytes()
                _inf = _files["_install.inf"].decode("cp1252")
                _inf = re.sub(r'(SCHEME_NAME\s*=\s*")[^"]*(")',
                              lambda m: m.group(1) + m.group(0).split('"')[1] + " Meme" + m.group(2), _inf)
                _inf = re.sub(r'(CUR_DIR\s*=\s*")[^"]*(")',
                              lambda m: m.group(1) + m.group(0).split('"')[1] + " Meme" + m.group(2), _inf)
                _files["_install.inf"] = _inf.encode("cp1252")
                add_folder_to_zip(zf, _folder + " Meme", _files)
            for arcname, data in extras_files(
                ROOT / "sources" / "extras" / "meme" / edition
            ):
                zf.writestr(arcname, data)
            zf.writestr("Extras/_manual install info.txt", MANUAL_INFO)
        built.append(marc)
        print("built", marc.name)
    print(f"windows archives: {len(built)}")
    return built


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="dist")
    ap.add_argument("--flavors", default="")
    a = ap.parse_args()
    build_windows(a.out, [f for f in a.flavors.split(",") if f] or None)
