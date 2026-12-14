#!/usr/bin/env python3
"""Verify built Linux archives in dist/.

Checks: expected archive set (42), index.theme present, canonical cursor
roles present (documented strokeless exceptions), symlinks resolve inside
the archive, Xcursor magic/TOC parse, universal ladder sizes present,
install.sh bundled.
"""

import struct
import sys
import tarfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build as B  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def xcursor_sizes(data):
    magic, hdr, ver, n = struct.unpack_from("<IIII", data, 0)
    if data[:4] != b"Xcur":
        raise ValueError("bad Xcursor magic")
    sizes = []
    for i in range(n):
        _typ, sub, pos = struct.unpack_from("<III", data, hdr + i * 12)
        sizes.append(sub)
    return sizes


def expected_archives():
    names = []
    for flavor_name, flavor in B.FLAVORS.items():
        v = flavor["version"]
        names.append(f"posys-{flavor_name}-linux-{v}.tar.xz")
        for slug in flavor["themes"]:
            names.append(f"posys-{flavor_name}-linux-{slug}-{v}.tar.xz")
    for _ed, _v in (
        ("original", "v1.5.0"),
        ("improved", "v2.0.0"),
        ("upgraded", "v2.1.0"),
    ):
        names.append(f"posys-{_ed}-extras-linux-{_v}.tar.xz")
    for _ed, _v in (
        ("original", "v1.5.0"),
        ("improved", "v2.0.0"),
        ("upgraded", "v2.1.0"),
    ):
        names.append(f"posys-{_ed}-meme-extras-linux-{_v}.tar.xz")
    for flavor_name, flavor in B.FLAVORS.items():
        v = flavor["version"]
        names.append(f"posys-{flavor_name}-windows-{v}.zip")
        for slug in flavor["themes"]:
            names.append(f"posys-{flavor_name}-windows-{slug}-{v}.zip")
    for _ed, _v in (
        ("original", "v1.5.0"),
        ("improved", "v2.0.0"),
        ("upgraded", "v2.1.0"),
    ):
        names.append(f"posys-{_ed}-extras-windows-{_v}.zip")
    for _ed, _v in (
        ("original", "v1.5.0"),
        ("improved", "v2.0.0"),
        ("upgraded", "v2.1.0"),
    ):
        names.append(f"posys-{_ed}-meme-extras-windows-{_v}.zip")
    return names


def check_windows_archive(path, flavor_name):
    import re
    import zipfile

    from cursorlib import parse_ani, parse_cur

    errors = []
    flavor = B.FLAVORS.get(flavor_name) if flavor_name else None
    with zipfile.ZipFile(path) as zf:
        names = zf.namelist()
        if "extras" in path.name and "meme" not in path.name:
            if not any(n.endswith("_manual install info.txt") for n in names):
                errors.append("manual install info missing")
            if not any(n.lower().endswith((".cur", ".ani")) for n in names):
                errors.append("no cursor files")
            return errors
        folders = {}
        for n in names:
            folder = n.split("/")[0]
            folders.setdefault(folder, []).append(n)
        for folder, members in folders.items():
            if folder == "Extras":
                continue
            infs = [m for m in members if m.endswith("_install.inf")]
            if not infs:
                errors.append(f"{folder}: _install.inf missing")
                continue
            inf_txt = zf.read(infs[0]).decode("cp1252", errors="replace")
            refs = re.findall(r'=\s*"([^"]+\.(?:cur|ani))"', inf_txt, re.I)
            basenames = {m.rsplit("/", 1)[-1] for m in members}
            for r in refs:
                if r not in basenames:
                    errors.append(f"{folder}: inf references missing file {r}")
            curs = [m for m in members if m.lower().endswith((".cur", ".ani"))]
            if len(curs) < 15:
                errors.append(f"{folder}: only {len(curs)} cursor files (<15)")
            for m in curs:
                data = zf.read(m)
                try:
                    if m.lower().endswith(".cur"):
                        sizes = {f["size"] for f in parse_cur(data)}
                        if flavor and flavor["ladder"]:
                            if sizes != set(B.STATIC_LADDER):
                                errors.append(f"{m}: universal sizes {sorted(sizes)}")
                        elif flavor:
                            if not sizes.issubset({32, 48, 64, 96, 128}):
                                errors.append(f"{m}: legacy sizes {sorted(sizes)}")
                    else:
                        frame_curs, _rates = parse_ani(data)
                        if not frame_curs:
                            errors.append(f"{m}: no ani frames")
                        elif flavor and flavor["ladder"]:
                            sizes = {f["size"] for f in parse_cur(frame_curs[0])}
                            if sizes != set(B.ANIM_LADDER):
                                errors.append(
                                    f"{m}: universal ani sizes {sorted(sizes)}"
                                )
                except Exception as e:
                    errors.append(f"{m}: parse failed: {e}")
    return errors


def check_archive(path, flavor_name):
    errors = []
    flavor = B.FLAVORS.get(flavor_name) if flavor_name else None
    with tarfile.open(path, "r:xz") as tf:
        members = {m.name: m for m in tf.getmembers()}
        names = set(members)
        if "install.sh" not in names:
            errors.append("install.sh missing")
        if "uninstall.sh" not in names:
            errors.append("uninstall.sh missing")
        # theme dirs: any posy-*/index.theme
        themes = {}
        for name in names:
            if name.endswith("/index.theme"):
                themes[name.split("/")[0]] = name[: -len("/index.theme")]
        for tdir in themes:
            prefix = f"{tdir}/cursors/"
            present = {n[len(prefix) :] for n in names if n.startswith(prefix)}
            # canonical files present?
            for role, (canonical, aliases) in B.ROLE_LINUX.items():
                # derive slug from dir name suffix
                s = tdir
                for pre in (
                    "posy-original-meme-",
                    "posy-improved-meme-",
                    "posy-upgraded-meme-",
                    "posy-upgraded-universal-",
                    "posy-original-universal-",
                    "posy-improved-universal-",
                    "posy-original-",
                    "posy-improved-",
                ):
                    if s.startswith(pre):
                        s = s[len(pre) :]
                        break
                if canonical not in present:
                    if role in B.MISSING_OK.get(s, set()):
                        continue
                    # Upstream Original schemes (except Default Left) ship
                    # no pin/person artwork; Improved integrates them.
                    if (
                        (
                            (flavor_name and flavor_name.startswith("original"))
                            or tdir.startswith("posy-original-")
                        )
                        and s != "default-left"
                        and role in ("pin", "person")
                    ):
                        continue
                    errors.append(
                        f"{tdir}: missing canonical {canonical} (role {role})"
                    )
                # symlink resolution
                for alias in aliases:
                    m = members.get(prefix + alias)
                    if m is not None and m.issym():
                        target = prefix + m.linkname
                        if target not in names:
                            errors.append(
                                f"{tdir}: broken symlink {alias} -> {m.linkname}"
                            )
            # size ladder checks on the pointer file
            ptr = prefix + "left_ptr"
            if ptr in members:
                data = tf.extractfile(ptr).read()
                try:
                    sizes = set(xcursor_sizes(data))
                except Exception as e:
                    errors.append(f"{tdir}: left_ptr parse failed: {e}")
                    sizes = set()
                if flavor and flavor["ladder"]:
                    for need in (16, 24, 32, 48, 64, 96, 128, 256):
                        if need not in sizes:
                            errors.append(
                                f"{tdir}: universal ladder missing size {need} in left_ptr"
                            )
                elif flavor:
                    if not {32, 48, 64, 96, 128}.issubset(sizes):
                        errors.append(
                            f"{tdir}: legacy ladder incomplete in left_ptr: {sorted(sizes)}"
                        )
    return errors


def check_readme(expected):
    import re

    errors = []
    md = (ROOT / "README.md").read_text()
    for url in re.findall(r"releases/download/[^/]+/([^)\s]+)", md):
        if url not in expected:
            errors.append(f"README: release link not in expected archives: {url}")
    for link in re.findall(r"\]\(([^)]+)\)", md) + re.findall(r'src="([^"]+)"', md):
        if link.startswith(("http://", "https://", "../../", "#")):
            continue
        if not (ROOT / link.split("#")[0]).exists():
            errors.append(f"README: broken relative link: {link}")
    return errors


def main():
    dist = ROOT / "dist"
    expected = expected_archives()
    all_errors = []
    present = (
        sorted(p.name for p in dist.glob("*.tar.xz"))
        + sorted(p.name for p in dist.glob("*.zip"))
        if dist.exists()
        else []
    )
    missing = [n for n in expected if n not in present]
    extra = [n for n in present if n not in expected]
    all_errors += check_readme(set(expected))
    if missing:
        all_errors += [f"MISSING archive: {n}" for n in missing]
    if extra:
        all_errors += [f"UNEXPECTED archive: {n}" for n in extra]
    for name in expected:
        path = dist / name
        if not path.exists():
            continue
        flavor_name = None
        for f in B.FLAVORS:
            if name.startswith(f"posys-{f}-linux"):
                flavor_name = f
        if name.endswith(".zip"):
            wflavor = None
            for f in B.FLAVORS:
                if name.startswith(f"posys-{f}-windows"):
                    wflavor = f
            errs = check_windows_archive(path, wflavor)
        else:
            errs = check_archive(path, flavor_name)
        all_errors += [f"{name}: {e}" for e in errs]
    if all_errors:
        print("VERIFY FAILED:")
        for e in all_errors:
            print(" -", e)
        return 1
    print(
        f"VERIFY OK: {len(expected)} archives, all themes/roles/ladders/symlinks valid"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
