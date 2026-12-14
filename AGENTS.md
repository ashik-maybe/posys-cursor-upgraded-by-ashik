# AGENTS.md — Posy's Cursors (Ultimate)

Dual-edition cursor themes (Original = Posy v1.5 pristine · Improved =
wrinkdater rebased on v1.5), Linux + Windows releases, universal DPI ladder.

## ⚡ Golden rules

1. `sources/` is truth. `dist/` is generated — **never hand-edit it or archives**.
2. **Editions never cross-contaminate:** `sources/original/` = Posy's pixels+hotspots
   untouched. `sources/improved/` = v1.5 + wrinkdater changes only per `MERGE.md`.
3. Displaced variants → `sources/extras/improved/upstream-variants/<role>/`, never delete.
4. License **CC BY-NC 4.0** (see `LICENSE`). Credit always: Posy (Michiel de Boer),
   wrinkdater, Neil Munck (Left), Jens-3302 (Unintrusive beam).
5. Branch `restructure/onepointfive` until maintainer says merge. **No merge/tag without explicit approval.**
6. Atomic commits (one concern each). Verify before committing. Clean tree at handoff.

## Map

```
sources/original/<slug>/<role>.cur|.ani    # 10 themes — Posy v1.5 as shipped
sources/improved/<slug>/<role>.cur|.ani    # 11 themes — merged (see MERGE.md)
sources/extras/original/<role>/<variant>.* # Posy's extras
sources/extras/improved/<role>/<variant>.* # union extras + displaced upstream variants
sources/extras/meme/<edition>/<role>/...   # opt-in "wrong finger" — meme packs ONLY
tools/build.py       # Linux flavors -> dist/*.tar.xz (44 archives)
tools/build_windows.py  # Windows flavors -> dist/*.zip (44 archives)
tools/windows_names.py  # upstream/wrinkdater filename + scheme tables
tools/cursorlib.py   # .cur/.ani parse/write + Xcursor writer (pixel-validated vs win2xcur)
tools/verify.py      # THE gate: expected archives, roles, symlinks, ladders
tools/install.sh     # unified X11+Wayland installer, bundled in every archive
tools/migrate_sources.py  # one-off migration that built sources/ (provenance, don't rerun blindly)
tools/make_showcase.py    # generated preview grids -> docs/showcase/generated/
docs/showcase/       # wrinkdater-era images + generated/
Containerfile        # python:3.12-slim, ENTRYPOINT tools/build.py
.github/workflows/release.yml  # tag v* -> container -> GitHub Release (dist/*.tar.xz)
MERGE.md CHANGELOG.md LICENSE README.md
```

## Conventions (pointers, not copies)

- Roles (17): `pointer help working busy beam forbidden hand pen alt precise move vertical horizontal diag-nesw diag-nwse pin person`
- Theme slugs, flavors, versions, bucket flags: `tools/build.py:THEMES, FLAVORS`
- Role → Linux canonical + aliases: `tools/build.py:ROLE_LINUX` (pin canonical; `ew-resize→sb_h_double_arrow`)
- Archive names: `posys-<flavor>-linux[-<theme>]-<version>.tar.xz`; extras `posys-<edition>-extras-linux-<v>.tar.xz`; meme `posys-<edition>-meme-extras-linux-<v>.tar.xz`
- Versions: Original assets `v1.5.0`, Improved `v2.0.0`, single release tag `v2.0.0`
- Extended source files use canonical role stems (`pointer.cur`, `busy.ani`); display filenames are a Windows-phase concern

## Commands

```sh
uv run --with pillow python tools/build.py    # full build -> dist/ (88 archives, ~10 min)
# subsets: --linux-only | --windows-only | --flavors original,improved
uv run --with pillow python tools/verify.py   # MUST print VERIFY OK
podman build -f Containerfile -t posys-cursors .
python3 tools/make_showcase.py          # regen preview grids
shellcheck -S warning tools/install.sh  # must be clean
# install smoke test (fake HOME):
tar -xf dist/posys-improved-universal-linux-v2.0.0.tar.xz -C /tmp/x
HOME=/tmp/fakehome sh /tmp/x/install.sh posy-improved-universal-default --size 32
```

## Task routing

| Task | Touch |
|---|---|
| New theme / variant theme | `sources/<edition>/<slug>/` + `build.py:THEMES,FLAVORS` + verify (auto via build tables) |
| New role | `build.py:ROLE_LINUX` + `verify.py` exceptions + all source themes |
| Change Linux name/alias | `build.py:ROLE_LINUX` only |
| Ladder sizes / hotspot scaling | `build.py:STATIC_LADDER, ANIM_LADDER, universal_images()` |
| Fix a cursor's pixels/hotspot | edition source file only; rebuild; `MERGE.md` if edition-crossing |
| Add an extra | `sources/extras/<edition>/<role>/<variant>.cur|.ani` (auto-packed) |
| Meme/wrong-finger content | `sources/extras/meme/...` ONLY — never main extras packs |
| Docs/showcase | `README.md` (users) / this file (agents) / `docs/showcase/` |
| Release workflow | `.github/workflows/release.yml` + `Containerfile` |

## Pitfalls (non-obvious, will bite)

- `.ani` format: frames live in `LIST fram` → `icon` subchunks; rate = anih jiffies (2 ≈ 33 ms) if no `rate` chunk. `cursorlib` handles it — don't hand-parse.
- `.cur` frames here are BMP-DIB 32bpp/1bpp (+few PNG), **not** Pillow-friendly ICO — always decode via `cursorlib.decode_frame`.
- **Strokeless:** `working` is a static `.cur`; `cross.cur` fills *forbidden* per upstream `.inf`; **no pin/person artwork exists** in either edition (`verify.py:MISSING_OK` + original-flavor exception).
- **Original pin/person:** only Default Left ships them upstream; other Original themes legitimately lack them (verify exception — don't "fix" by inventing).
- **Universal excludes bucket themes** (`*-125-175`): dense ladder subsumes them; Legacy flavors keep them.
- **Posy's `.ai`/`.svg` sheet is preview artwork — pixel-validation REJECTED it** for frame gen (diff ratios 0.37–0.98). Files are gitignored/not in repo. Don't wire vectors in without re-validation; raster ladder is the shipped path.
- Xcursor writer is pixel-identical to win2xcur output (validated) — no win2xcur dependency. Don't reintroduce it.
- Full build ≈7 min (universal animated ladders dominate). `--flavors` builds a subset; extras/meme packs key off `original`/`improved` inclusion.
- `install.sh --extra` copies over an *installed* theme; wrong-theme errors exit 1 by design.

## Release checklist

1. `uv run --with pillow python tools/build.py && uv run --with pillow python tools/verify.py` → VERIFY OK (88 archives)
2. Smoke-install from all-in-one + one per-theme archive (fake HOME)
3. Maintainer approval → `git tag v2.0.0` → workflow uploads `dist/*.tar.xz` + `dist/*.zip`
4. Release notes: group by flavor (Original v1.5.0 assets / Improved v2.0.0 / extras / meme)
5. Windows: Original uses verbatim upstream `.inf` templates in `sources/original/<slug>/_install.inf`; Improved infs are generated by `build_windows.improved_inf()`. Universal = same infs (scheme renamed + " (Universal DPI)"). Legacy Windows files are byte copies (BMP, XP-era); Universal rebuilds with PNG frames ≥192px (Vista+) and BMP below (see `cursorlib.write_cur(png_threshold=192)`). No Windows machine in CI — structural verify only; say so in release notes.

## Working agreements

- Split large tasks by folder/file ownership; a coordinating reviewer checks each phase gate before commit.
- Retry transient tool/provider failures a few times before escalating; report persistent blockers with exact errors.

## Done definition

`verify.py` OK · shellcheck clean · install smoke test passes · atomic commit(s) · `git status` clean · no merge/tag without approval.
