# AGENTS.md — Posy's Cursors (Ultimate)

Everything a human or AI agent needs to work on this project correctly.
User-facing docs live in `README.md`; merge history in `MERGE.md`.

## What this project is

Complete Posy cursor collection (by Posy / Michiel de Boer), in two editions:

- **Original** — upstream v1.5 artwork exactly as shipped.
- **Improved** — wrinkdater's improvements (hotspots, colors, tail-less
  pointers, pin/person roles, extra schemes) rebased onto upstream v1.5.

Both editions build for **Linux** (`.tar.xz`, Xcursor) and **Windows**
(`.zip`, `.cur`/`.ani` + `_install.inf`), each in *Legacy* sizes and
*Universal DPI ladder* sizes. License: **CC BY-NC 4.0** (`LICENSE`).
Always credit: Posy, wrinkdater, Neil Munck (Left), Jens-3302 (Unintrusive beam).

## Golden rules

1. `sources/` is the only hand-edited artwork. `dist/` is generated — never edit it or archives.
2. Editions are three tiers: `sources/original/` = Posy's pixels and hotspots untouched; `sources/improved/` = v1.5 base plus wrinkdater changes only, per `MERGE.md`; `sources/upgraded/` = Improved-derived artwork plus Upgraded changes, with any Improved-derived modifications noted in `MERGE.md`.
3. Never delete a displaced variant silently — extras preserve prior work.
4. No merging to `main` and no release tags without the maintainer's explicit approval.
5. Atomic commits (one concern each); verify before committing; leave a clean tree.

## Repository map

```
sources/original/<theme>/<role>.cur|.ani      themes, upstream v1.5 (+ verbatim _install.inf templates)
sources/improved/<theme>/<role>.cur|.ani      themes, merged lineage
sources/upgraded/<theme>/<role>.cur|.ani       themes, Improved-derived plus Upgraded changes
sources/extras/original/<role>/<variant>.*    upstream extras
sources/extras/improved/<role>/<variant>.*    union extras + displaced upstream variants
sources/extras/upgraded/<role>/<variant>.*    Upgraded extras
sources/extras/meme/<edition>/<role>/...      opt-in "wrong finger" novelties (meme packs only; editions include upgraded)
tools/build.py          Linux archives built per flavor -> dist/*.tar.xz
tools/build_windows.py  Windows archives built per flavor -> dist/*.zip
tools/windows_names.py  upstream/wrinkdater filename + scheme-name tables
tools/cursorlib.py      .cur/.ani parse/write + Xcursor writer (pixel-validated vs win2xcur)
tools/verify.py         gate: expected 152 archives, roles, symlinks, inf refs, ladders
tools/install.sh        unified X11+Wayland installer (bundled in Linux archives)
tools/migrate_sources.py  one-off migration that produced sources/ (provenance)
tools/make_showcase.py  preview grids -> docs/showcase/generated/
tools/make_banner.py    README hero banner -> docs/showcase/banner.png
docs/showcase/          classic wrinkdater images + generated/ previews
Containerfile           python:3.12-slim + uv; ENTRYPOINT tools/build.py
.github/workflows/release.yml   tag v* -> container build -> GitHub Release
MERGE.md  CHANGELOG.md  LICENSE  README.md
```

## Naming conventions

- **Roles (17):** `pointer help working busy beam forbidden hand pen alt precise move vertical horizontal diag-nesw diag-nwse pin person`
- **Themes, flavors, versions, archive names:** defined in `tools/build.py`
  (`THEMES`, `FLAVORS`, `ROLE_LINUX`) — point there, don't copy lists into docs.
- **Windows filenames/schemes:** `tools/windows_names.py`; folder + scheme
  names must stay distinct per flavor so editions install side-by-side.
- Archive pattern: `posys-<flavor>-<platform>[-<theme>]-<version>.tar.xz|.zip`;
  extras `posys-<edition>-extras-<platform>-<version>.*`; meme prefix `meme-`.
- Versions: Original assets `v1.5.0`, Improved `v2.0.0`, Upgraded `v2.1.0`, one release tag `v2.1.0`.

## Flavor matrix

| Flavor | Artwork | Sizes | Platforms |
|---|---|---|---|
| `original` | sources/original | legacy 32–128 (+125&175% buckets) | Linux + Windows |
| `original-universal` | sources/original | ladder 16–256 (anim. 16–128), includes bucket themes | Linux + Windows |
| `improved` | sources/improved | legacy 32–128 (+125&175% buckets) | Linux + Windows |
| `improved-universal` | sources/improved | ladder 16–256 (anim. 16–128), includes bucket themes | Linux + Windows |
| `upgraded` | sources/upgraded | legacy 32–128 (+125&175% buckets) | Linux + Windows |
| `upgraded-universal` | sources/upgraded | ladder 16–256 (anim. 16–128), includes bucket themes | Linux + Windows |

## Commands

```sh
uv run --with pillow python tools/build.py          # all 152 archives (~10 min)
uv run --with pillow python tools/build.py --linux-only
uv run --with pillow python tools/build.py --windows-only
uv run --with pillow python tools/build.py --flavors original,improved,upgraded
uv run --with pillow python tools/verify.py         # must print VERIFY OK
shellcheck -S warning tools/install.sh              # must be clean
uv run --with pillow python tools/make_showcase.py  # preview grids
uv run --with pillow python tools/make_banner.py    # README banner
podman build -f Containerfile -t posys-cursors .    # reproducible build image
```

Install smoke test (fake HOME):

```sh
tar -xf dist/posys-improved-universal-linux-v2.0.0.tar.xz -C /tmp/x
HOME=/tmp/fakehome sh /tmp/x/install.sh posy-improved-universal-default --size 32
```

## Task routing — where to change what

| Task | Touch |
|---|---|
| New theme | `sources/<edition>/<slug>/` + `build.py:THEMES,FLAVORS` + `windows_names.py` + inf template (Original) — see Recipes |
| New cursor role | `build.py:ROLE_LINUX` + every theme's sources + verify exceptions |
| Linux name/alias change | `build.py:ROLE_LINUX` only |
| Windows filename/scheme change | `tools/windows_names.py` (+ inf template if Original). Source `<role>.cur/.ani` filenames NEVER change — canonical role stems are permanent |
| Ladder sizes, hotspot scaling | `build.py:STATIC_LADDER, ANIM_LADDER, universal_images()` |
| Fix pixels/hotspot of a cursor | only that edition's source file; follow `MERGE.md` if cross-edition |
| Add an extra | `sources/extras/<edition>/<role>/<variant>.cur|.ani` (auto-packed both platforms) |
| Meme/wrong-finger content | `sources/extras/meme/...` only — never main extras packs |
| Preview images / banner | `tools/make_showcase.py`, `tools/make_banner.py` |
| Release automation | `.github/workflows/release.yml`, `Containerfile` |

## End-to-end recipes

**Add a theme:** ① create `sources/<edition>/<slug>/<role>.cur|.ani` for every role it ships
(slug = lowercase-hyphen descriptive name, e.g. `black-point-outside`) ② register slug in
`build.py:THEMES` + add it to every flavor of its edition it belongs to (Universal too,
unless it is a 125&175% bucket variant) ③ add `windows_names.py` entries (filenames per
edition; Original also needs its upstream `_install.inf` extracted verbatim from Posy's
release zip into the source dir) ④ if it legitimately lacks roles, record them in
`build.py:MISSING_OK[slug]` ⑤ run `make_showcase.py`, add README rows ⑥ full build + verify.

**Add a role:** ① add source file to every theme that ships it ② `build.py:ROLE_LINUX`
(canonical + aliases) ③ `build_windows.SCHEME_ORDER` + `COPY_ORDER` + `windows_names` per theme
④ `make_showcase.ROLE_ORDER` ⑤ verify exceptions if some themes legitimately lack it ⑥ rebuild + verify.

**Add an extra:** place file at `sources/extras/<edition>/<role>/<variant>.cur|.ani`
(role dir name MUST be a canonical role — packers skip anything else silently; the file
stem becomes the variant name verbatim, so name it cleanly);
meme content goes to `sources/extras/meme/<edition>/<role>/` instead. Rebuild + verify.

**Change artwork:** edit only the owning edition's source file. If the change
crosses editions, record it in `MERGE.md` first. Rebuild + verify; displaced
old versions go to extras, never vanish.

**Bump version / release:** versions live in `build.py:FLAVORS` (Original `v1.5.0`,
Improved `v2.0.0`); editions version independently — patch = packaging fixes,
minor = new theme/role/artwork, major = new upstream base. Update those values,
every README release URL, `CHANGELOG.md`, and any literal version examples in
this file, together; then follow the Release checklist below.

**Generated text files** (infs, info texts, pack READMEs) must carry attribution
headers crediting Posy and, for Improved, wrinkdater — see existing files as templates.

## Troubleshooting

| Symptom | Likely cause → fix |
|---|---|
| `ModuleNotFoundError: PIL` | not running under uv → `uv run --with pillow python ...` |
| verify: missing canonical role | theme legitimately lacks it (see Known exceptions) or source file missing/misnamed — check role stem spelling |
| verify: inf references missing file | `windows_names.py` filename ≠ assembled filename for that flavor |
| build warns `missing source theme` | slug registered in FLAVORS but no `sources/<edition>/<slug>/` dir (or vice versa) |
| extra not in archive | file not under `sources/extras/<edition>/<canonical-role>/` (packers skip silently) |
| install.sh: theme not found | run it from the extracted archive root; theme must sit beside the script |

## Format & pipeline facts (hard-won)

- `.cur` frames are BMP-DIB 32bpp/1bpp (+ a few PNG) — decode via
  `cursorlib.decode_frame`, never assume Pillow ICO handling.
- `.ani` frames live in `LIST fram` → `icon` subchunks; frame rate comes
  from the `rate` chunk or anih jiffies (2 ≈ 33 ms). `cursorlib` handles both.
- Xcursor writer output is pixel-identical to win2xcur (validated) — no external converter needed.
- Legacy Windows files are byte copies of sources (BMP, XP-era compatible).
  Universal Windows rebuilds with BMP frames <192px and PNG frames ≥192px
  (`cursorlib.write_cur(png_threshold=192)`), Vista+ for the large frames.
- Original Windows uses verbatim upstream `_install.inf` templates committed
  in `sources/original/<slug>/` (CRLF preserved via `.gitattributes`).
  Improved infs are generated by `build_windows.improved_inf()`.
  Universal variants reuse the same inf with scheme renamed `+ " (Universal DPI)"`.
- Posy's vector sheet (`.ai`/`.svg`, not in this repo) is preview artwork:
  pixel-validation rejected it for frame generation. Do not wire vectors
  in without re-running that validation. Raster ladder is the shipped path.
- No Windows machine exists in CI: Windows correctness is structural
  (templates byte-faithful, verify checks inf refs/formats/ladders). Say so in release notes.

## Known exceptions (do not "fix")

- **Strokeless (Original):** `working` is a static `.cur`; upstream `cross.cur` fills the *forbidden* role; no pin/person artwork exists in Original.
- **Strokeless (Improved):** no pin/person artwork exists in Improved.
- **Strokeless (Upgraded):** complete set including derived strokeless-style pin/person.
- **Original pin/person:** only Default Left (`default-left`) ships them upstream; other Original themes legitimately lack them (exception logic in `verify.py` + `build.py:MISSING_OK`).
- **`linux/custom`** from the pre-restructure tree was a one-off build — superseded by extras variants, intentionally not carried over.

## Release process

1. Full build + `verify.py` → `VERIFY OK` (152 archives), smoke-install tests pass.
2. Maintainer approval → `git tag v2.1.0`.
3. Workflow builds the container and uploads `dist/*.tar.xz` + `dist/*.zip`.
4. Release notes group assets by edition/flavor, with the Windows structural-verification caveat.
5. Refresh GitHub repo metadata if anything changed: `gh repo edit` description/homepage/topics.

## Working agreements

- Split large tasks by folder/file ownership; a coordinating reviewer checks each gate before commit.
- Retry transient tool/provider failures a few times before escalating; report persistent blockers with exact errors.

## Done definition

Verify OK · shellcheck clean · install smoke test passes · atomic commit(s) · clean `git status` · no merge/tag without approval.
