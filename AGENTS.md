# AGENTS.md — Posy's Cursors (Ultimate)

Repo for AI coding agents working on this project. Human summary: `README.md`.
Merge history/decisions: `MERGE.md`. Version history: `CHANGELOG.md`.

## Golden rules

1. **Sources are truth; `dist/` is generated.** Never hand-edit anything in
   `dist/` or inside release archives. Change `sources/` or `tools/`, rebuild.
2. **Two editions, never cross-contaminate artwork:**
   - `sources/original/` = Posy (Michiel de Boer) v1.5 artwork, untouched.
     Hotspots/pixels exactly as upstream shipped.
   - `sources/improved/` = v1.5 base + wrinkdater improvements (per `MERGE.md`:
     wrinkdater hotspots rebuilt onto upstream pixels, his recolors/tail-less
     pointers, pin/person roles). See MERGE.md before touching a merged file.
3. **Respect both authors.** Displaced variants go to
   `sources/extras/improved/upstream-variants/` (by role), never deleted.
   Attribution (Posy, Neil Munck, wrinkdater, Jens-3302) stays in README/LICENSE.
4. **License is CC BY-NC 4.0** — non-commercial only, attribution required.

## Layout

```
sources/original/<theme>/<role>.cur|.ani      # 10 themes, Posy v1.5
sources/improved/<theme>/<role>.cur|.ani      # 11 themes (adds mono-black-point-outside)
sources/extras/original/<role>/<variant>.*    # Posy's extras
sources/extras/improved/<role>/<variant>.*    # union extras + displaced variants
sources/extras/meme/<edition>/<role>/*        # opt-in "wrong finger" novelties,
                                              # shipped as separate meme packs only
tools/build.py        # builds all Linux flavors/archives into dist/
tools/cursorlib.py    # .cur/.ani parse/write, Xcursor writer (pixel-validated)
tools/verify.py       # verifies dist/ archives (roles, symlinks, ladders)
tools/install.sh      # bundled installer (X11+Wayland), shipped in archives
tools/migrate_sources.py  # one-off migration that produced sources/ (provenance)
docs/showcase/        # preview images
Containerfile         # python:3.12-slim + Pillow/cairosvg; ENTRYPOINT build.py
.github/workflows/release.yml  # tag v* -> container build -> GitHub Release
MERGE.md  CHANGELOG.md  LICENSE  README.md
```

Canonical role filenames (17): `pointer help working busy beam forbidden
hand pen alt precise move vertical horizontal diag-nesw diag-nwse pin person`.
Note: strokeless `working` is a static `.cur`; strokeless has no pin/person
artwork in either edition (documented exception in verify). Upstream
Strokeless `cross.cur` fills the *forbidden* role (see its `.inf`).

## Flavors (Linux archives, v1.5.0 / v2.0.0)

| Flavor | Source | Ladder |
|---|---|---|
| `original` | sources/original | legacy 32–128 (incl. 125&175% bucket themes) |
| `original-universal` | sources/original | 16–256 static / 16–128 animated |
| `improved` | sources/improved | legacy 32–128 (incl. buckets) |
| `improved-universal` | sources/improved | 16–256 / 16–128 |

Universal excludes bucket themes (subsumed by the dense ladder).
Role → Linux canonical + aliases live in `tools/build.py:ROLE_LINUX`
(fixed: `pin` canonical, `ew-resize → sb_h_double_arrow`).

## Build & verify

```sh
pip install Pillow            # or use the container
python3 tools/build.py        # -> dist/*.tar.xz (44 archives incl. 2 meme packs)
python3 tools/verify.py       # must print VERIFY OK
podman build -f Containerfile -t posys-cursors .   # reproducible build
```

## DPI ladder notes

- Frames derive from each file's largest embedded frame (area/Lanczos
  resize); existing sizes are reused byte-exact when present in legacy mode.
- Hotspots scale per size from the master frame (Posy's in Original,
  wrinkdater's corrected ones in Improved).
- Posy's vector sheet (`.ai`/`.svg` from michieldb.nl) is **preview
  artwork, validated and rejected** for frame generation — do not wire it
  in without re-running pixel-diff validation. The files are intentionally
  not in this repo (gitignored); re-download if ever needed.

## Workflow expectations

- Work on `restructure/onepointfive` (or a fresh topic branch); **never
  merge to `main` without the maintainer's explicit go-ahead**.
- Atomic commits, one concern per commit, verify before each commit.
- Windows packaging (`.inf` generation, zips) is Phase 10/future — the
  Linux pipeline is the shipped product for now. `tools/build.py` accepts
  `--linux-only` (currently the only mode).
- Release: tag `v*` → workflow builds container → uploads `dist/*.tar.xz`.
