<img alt="Posys Cursors Improved by wrinkdater" src="./docs/showcase/Posys Cursors Improved by wrinkdater.png" />

# Posy's Cursors — Ultimate Edition

The complete Posy's Cursor collection by **Posy (Michiel de Boer)**, with the
**wrinkdater Improved** lineage rebased onto the latest upstream release
(**v1.5**, 2026-10-06), plus universal DPI scaling so every theme looks right
at any screen resolution and cursor size.

> *I am not responsible if anything happens to software or hardware.*
> Cursors and installers are backwards compatible from WinXP to Win11.

## Download (Linux)

From the [GitHub Releases](../../releases) page — pick your flavor and theme.
Every highlight below the all-in-one row is also available as a single-theme
archive named `posys-<flavor>-linux-<theme>-<version>.tar.xz`.

| Flavor | All-in-one archive | Themes |
|---|---|---|
| **Original** (Posy v1.5, pristine) | `posys-original-linux-v1.5.0.tar.xz` | default, black, mono, mono-black, strokeless, default-left, black-point-outside, default-125-175, black-125-175, black-point-outside-125-175 |
| **Original Universal** (Posy v1.5 + DPI ladder) | `posys-original-universal-linux-v1.5.0.tar.xz` | default, black, mono, mono-black, strokeless, default-left, black-point-outside |
| **Improved** (wrinkdater, legacy sizes) | `posys-improved-linux-v2.0.0.tar.xz` | all Original themes + mono-black-point-outside |
| **Improved Universal** (wrinkdater + DPI ladder) | `posys-improved-universal-linux-v2.0.0.tar.xz` | default, black, mono, mono-black, strokeless, default-left, black-point-outside, mono-black-point-outside |

Extras packs: `posys-original-extras-linux-v1.5.0.tar.xz` (Posy's extras) and
`posys-improved-extras-linux-v2.0.0.tar.xz` (union of both authors' extras:
tailed/notail pointers, beam & precise variants, skin-tone hands,
pin/person variants, Max-128 animations).

Opt-in novelty pack (kept separate from the extras above):
`posys-original-meme-extras-linux-v1.5.0.tar.xz` /
`posys-improved-meme-extras-linux-v2.0.0.tar.xz` — the "wrong finger"
hand/pin/person novelty cursors from both authors' extras.

Windows archives are planned for a later release; the source trees in
`sources/` are already Windows-ready.

### Which flavor should I pick?

- **Original** — exactly what Posy ships, untouched. Choose this for authenticity.
- **Original Universal** — same artwork, but built at 16–256 px so fractional
  scaling (125/150/175%) and any Linux cursor size (16–64+) stays crisp.
- **Improved** — tail-less pointers, corrected hotspots & colors, extra
  pin/person roles — the wrinkdater improvements, on the v1.5 base.
- **Improved Universal** — Improved artwork **and** the full DPI ladder. ← start here

## Install (Linux)

```sh
tar -xf posys-improved-universal-linux-v2.0.0.tar.xz
cd posys-improved-universal-linux-v2.0.0   # folder name inside the archive
./install.sh posy-improved-universal-default --size 32
```

`install.sh` handles X11 and Wayland (GNOME, KDE, wlroots, XWayland,
Flatpak) and is idempotent — re-running replaces its config lines instead
of appending duplicates.

Extras, after installing a theme:

```sh
./install.sh --extra beam/beam-free-center
```

DPI/size guide: 1080p ≈ 24, 1440p ≈ 32, 4K ≈ 48; with fractional scaling
the Universal themes serve every size exactly (16–256 px embedded).

## The DPI story

Stock cursor files embed only 32/48/64/96/128 px frames, so small sizes
(16–24) get downscaled blur and fractional scaling lands between frames.
The **Universal** flavors rebuild every cursor as a dense ladder
(16, 20, 24, 32, 40, 48, 56, 64, 72, 80, 96, 112, 128, 160, 192, 256;
animated to 128) derived from Posy's largest frames with per-size
hotspot scaling — one theme for any display. Posy's vector sheet
(`.ai`/`.svg` from michieldb.nl) was evaluated for exact-size rendering
and rejected by pixel validation (it is preview artwork, not production
frames), so all sizes derive from his raster frames — see `MERGE.md`.

## Building

```sh
podman build -t posys-cursors -f Containerfile .
podman run --rm -v "$PWD/dist:/app/dist" posys-cursors
# or locally:  pip install Pillow && python3 tools/build.py
python3 tools/verify.py
```

## Credits & license

- Original design/artwork: **Posy (Michiel de Boer)** — michieldb.nl/other/cursors
- Improved lineage: **wrinkdater** (hotspots, pin/person roles, recolors,
  tail removal, Mono Black Point Outside, extras) — rebased on v1.5 here
- Left-handed mirroring: **Neil Munck** · Unintrusive beam: **Jens-3302**
- Linux ports, DPI ladder, packaging: this repository (`CHANGELOG.md`)

License: **[Attribution-NonCommercial (CC BY-NC 4.0)](https://creativecommons.org/licenses/by-nc/4.0/deed.en)**
— free to use, change and distribute for non-commercial use. See `LICENSE`.

Showcase images: [`docs/showcase/`](docs/showcase/) ·
Merge decisions: [`MERGE.md`](MERGE.md) · History: [`CHANGELOG.md`](CHANGELOG.md)
