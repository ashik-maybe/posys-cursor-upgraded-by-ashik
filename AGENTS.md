# AGENTS.md — Posy's Cursors (Ultimate)

Everything a human or AI agent needs to work on this project correctly.
Users read `README.md`; merge history is `MERGE.md`; versions are `CHANGELOG.md`.

## What this is

Complete Posy cursor collection (Posy / Michiel de Boer) in three tiers:

- **Original** — upstream v1.5 artwork, untouched.
- **Improved** — wrinkdater's improvements (hotspots, colors, tail-less
  pointers, pin/person roles, extra schemes) rebased onto v1.5.
- **Upgraded** — Improved + ashik's documented fixes (current Left beam/precise,
  completed Strokeless set, left-handed meme variants).

All tiers ship for **Linux** (`.tar.xz`, Xcursor) and **Windows**
(`.zip`, `.cur`/`.ani` + `_install.inf`), each in *Legacy* sizes and
*Universal DPI ladder* sizes. License: **CC BY-NC 4.0** (`LICENSE`).
Always credit Posy, wrinkdater, Neil Munck (Left), Jens-3302 (Unintrusive beam).

## Golden rules

1. `sources/` is the only hand-edited artwork. `dist/` is generated — never edit it or archives.
2. Tiers never cross-contaminate: Original = Posy's pixels/hotspots untouched;
   Improved = v1.5 + wrinkdater changes only (`MERGE.md`); Upgraded = Improved
   + ashik changes, each recorded in `MERGE.md`.
3. Never silently delete a displaced variant — extras preserve prior work.
4. No merging to `main`, no tags, without the maintainer's explicit approval.
5. Atomic commits (one concern each); verify before committing; clean tree at handoff.
6. Generated text files (infs, info texts, pack READMEs) carry attribution headers.

## Map

```
sources/original/<theme>/<role>.cur|.ani       10 themes, upstream v1.5 (+ verbatim _install.inf)
sources/improved/<theme>/<role>.cur|.ani       11 themes, merged lineage
sources/upgraded/<theme>/<role>.cur|.ani       11 themes, Improved + ashik fixes
sources/extras/{original,improved,upgraded}/<role>/<variant>.*
sources/extras/meme/<edition>/<role>/...       opt-in wrong-finger novelties (per-edition packs)
tools/build.py           Linux flavors -> dist/*.tar.xz
tools/build_windows.py   Windows flavors -> dist/*.zip
tools/windows_names.py   upstream/wrinkdater filename + scheme-name tables
tools/cursorlib.py       .cur/.ani parse/write, Xcursor writer (pixel-validated)
tools/verify.py          gate: 152 archives, roles, symlinks, inf refs, ladders, README links
tools/install.sh         interactive + scripted installer (bundled in Linux archives)
tools/uninstall.sh       uninstaller: posy-* only, confirms, resets DE to Adwaita
tools/migrate_sources.py one-off migration provenance (don't rerun blindly)
tools/make_showcase.py   preview grids -> docs/showcase/generated/
tools/make_banner.py     README banner -> docs/showcase/banner.png
docs/showcase/           classic images + generated/
Containerfile            python:3.12-slim + uv, ENTRYPOINT tools/build.py
.github/workflows/release.yml   tag v* -> container -> GitHub Release
```

## Conventions (pointers — don't copy lists into docs)

- Roles (17): `pointer help working busy beam forbidden hand pen alt precise move vertical horizontal diag-nesw diag-nwse pin person`
- Themes/flavors/versions: `tools/build.py:THEMES, FLAVORS, ROLE_LINUX`
- Windows names/schemes: `tools/windows_names.py`; distinct per flavor so editions install side-by-side
- Archives: `posys-<flavor>-<platform>[-<theme>]-<version>.tar.xz|.zip`;
  extras `posys-<edition>-extras-<platform>-<version>.*`;
  meme `posys-<edition>-meme-extras-<platform>-<version>.*`
- Versions: Original `v1.5.0` · Improved `v2.0.0` · Upgraded `v2.1.0`; one release tag = the highest edition version (currently `v2.1.0`). Archive count is derived (`verify.expected_archives()` from FLAVORS) — never hand-count; update literals here when it changes
- Slugs: lowercase-hyphen. Source `<role>.cur/.ani` filenames are permanent; Windows display names live only in `windows_names.py`.

## Flavors (6) — every theme in every flavor of its edition

| Flavor | Source | Sizes |
|---|---|---|
| `original` / `original-universal` | sources/original | legacy 32–128 / ladder 16–256 (anim. 16–128) |
| `improved` / `improved-universal` | sources/improved | same |
| `upgraded` / `upgraded-universal` | sources/upgraded | same |

Universal includes the three `*-125-175` bucket themes in all editions.

## Commands

```sh
uv run --with pillow python tools/build.py          # all 152 archives (~10 min)
uv run --with pillow python tools/build.py --linux-only | --windows-only | --flavors a,b,c
uv run --with pillow python tools/verify.py         # MUST print VERIFY OK
shellcheck -S warning tools/install.sh tools/uninstall.sh
uv run --with pillow python tools/make_showcase.py  # preview grids
uv run --with pillow python tools/make_banner.py    # README banner
podman build -f Containerfile -t posys-cursors .
```

Install: scripted `install.sh <theme> [--size N] [--extra <role>/<variant>]`;
interactive (TTY, or `--interactive`) prompts theme → size → desktop-integration
Y/n → optional extra. Uninstall: `uninstall.sh [--theme <name> | --all]`
(interactive picker by default; confirms before deleting; resets DE to
Adwaita and strips Xcursor lines when the active theme is removed).
Smoke test: unpack an archive to a temp dir, run with a fake `HOME`, verify
install + uninstall leave no trace.

## Task routing

| Task | Touch |
|---|---|
| New theme | sources dir + `build.py:THEMES/FLAVORS` + `windows_names.py` (+ Original inf template) — see Recipes |
| New role | `build.py:ROLE_LINUX` + `build_windows.SCHEME_ORDER/COPY_ORDER` + `make_showcase.ROLE_ORDER` + all themes |
| Linux alias/name | `build.py:ROLE_LINUX` only |
| Windows filename/scheme | `tools/windows_names.py` (+ Original inf template in sources/) |
| Ladder/hotspot scaling | `build.py:STATIC_LADDER, ANIM_LADDER, universal_images()` |
| Artwork fix | owning edition's source file only; record cross-edition changes in `MERGE.md` |
| Extra | `sources/extras/<edition>/<role>/<variant>.cur\|.ani` (auto-packed) |
| Meme content | `sources/extras/meme/<edition>/<role>/` only — never main extras |
| Previews/banner | `tools/make_showcase.py`, `tools/make_banner.py` |
| Release automation | `.github/workflows/release.yml`, `Containerfile` |

## Recipes

**Add a theme:** ① sources for every shipped role (slug = lowercase-hyphen)
② register in `THEMES` + every flavor of its edition (Universal too, buckets included)
③ `windows_names.py` (+ upstream `_install.inf` verbatim for Original, extracted from Posy's zip)
④ legitimately-missing roles → add `build.py:MISSING_OK[slug] = {"pin", "person"}` (Original themes also auto-exempt via verify's original-prefix rule)
⑤ showcase + README rows ⑥ full build + verify.

**Add a role:** ① source files ② `ROLE_LINUX` ③ `SCHEME_ORDER/COPY_ORDER` + `windows_names`
④ `make_showcase.ROLE_ORDER` ⑤ verify exceptions if legitimately absent somewhere ⑥ rebuild + verify.

**Add an extra/meme:** `sources/extras/<edition>/<role>/<variant>.<ext>` — role dir MUST be a
canonical role (packers skip others silently); stem becomes the variant name verbatim.
Meme variants encode handedness+colorway in the name (`hand-wrong-finger-left`,
`pin-wrong-finger-mono-black`); Upgraded adds derived left pin/person mirrors.

**Bump version:** editions version independently (patch = packaging fix, minor = new
theme/role/artwork, major = new upstream base). Update `build.py:FLAVORS` values, every
README release URL, `CHANGELOG.md`, and version literals in this file — together.

## Troubleshooting

| Symptom | Cause → fix |
|---|---|
| `ModuleNotFoundError: PIL` | not under uv → `uv run --with pillow python ...` |
| verify: missing canonical role | legitimate exception (below) or missing/misnamed source stem |
| verify: inf references missing file | `windows_names.py` ≠ assembled filename |
| extra not in archive | wrong parent dir (must be canonical role under the right edition) |
| `install.sh: theme not found` | run from extracted archive root; theme dir must sit beside the script |

## Format & pipeline facts

- `.cur` frames: BMP-DIB 32bpp/1bpp (+ few PNG) — decode via `cursorlib.decode_frame`, never Pillow ICO assumptions.
- `.ani`: frames in `LIST fram` → `icon` subchunks; rate from `rate` chunk or anih jiffies (2 ≈ 33 ms). `cursorlib` handles it.
- Xcursor writer is pixel-identical to win2xcur (validated) — no external converter.
- Windows Legacy = byte copies of sources (BMP, XP-era). Universal rebuilds: BMP <192px, PNG ≥192px (`cursorlib.write_cur(png_threshold=192)`), Vista+ for large frames.
- Original Windows infs are verbatim upstream templates (`sources/original/<slug>/_install.inf`, CRLF preserved). Improved/Upgraded infs generated by `build_windows.improved_inf()`; Universal renames scheme `+ " (Universal DPI)"`.
- Posy's vector sheet (`.ai`/`.svg`, not in repo) is preview artwork — pixel-validation rejected it for frame generation. Raster ladder is the shipped path; don't re-wire vectors without re-validation.
- No Windows machine in CI: Windows correctness is structural (faithful templates + verify). State this in release notes.

## Known exceptions (do not "fix")

- **Strokeless Original/Improved:** static `working` `.cur`; upstream `cross.cur` fills *forbidden*; no pin/person artwork.
- **Strokeless Upgraded:** complete — pin/person derived strokeless-style (see `MERGE.md`).
- **Original pin/person:** only `default-left` ships them upstream; other Original themes legitimately lack them (verify exception + `MISSING_OK`).
- **Meme handedness:** left-handed wrong-finger pin/person exist only in Upgraded (derived mirrors); mono hand variants don't exist from either author.
- **`linux/custom`** (pre-restructure) was a one-off build — superseded by extras, intentionally dropped.

## Release process

1. Full build + verify → `VERIFY OK` (152 archives); install/uninstall smoke tests pass.
2. Maintainer approval → `git tag v2.1.0`.
3. Workflow builds container, uploads `dist/*.tar.xz` + `dist/*.zip`.
4. Release notes grouped by edition/flavor (+ Windows structural-verification caveat).
5. Refresh GitHub repo metadata if changed: `gh repo edit` description/homepage/topics.

## Working agreements

- Split large tasks by folder/file ownership; a coordinating reviewer checks each gate before commit.
- Retry transient tool/provider failures a few times before escalating; report persistent blockers with exact errors.

## Done definition

Verify OK · shellcheck clean · install/uninstall smoke tests pass · atomic commits · clean tree · no merge/tag without approval.
