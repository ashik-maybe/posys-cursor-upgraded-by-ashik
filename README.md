<img alt="Posy's Cursor Upgraded by ash" src="./docs/showcase/banner.png" width="100%">

# Posy's Cursors — Ultimate Edition

Hand-drawn cursors by **Posy (Michiel de Boer)**, kept complete: his latest
upstream release (**v1.5**, 2026-10-06), refined across editions, and a
**universal DPI ladder** so every theme stays crisp at any screen resolution
and cursor size — on Linux and Windows.

**Lineage:** Original (Posy, v1.5) → Improved (wrinkdater, rebased on v1.5) →
Upgraded (ash, built on Improved).

> *I am not responsible if anything happens to software or hardware.*

## 🚀 Quick start (Linux)

```sh
tar -xf posys-improved-universal-linux-v2.0.0.tar.xz
./install.sh posy-improved-universal-default --size 32
```

That's it — the installer covers GNOME, KDE, wlroots/Wayland, XWayland
and Flatpak, and re-running it *replaces* its config lines instead of
duplicating them. For a full effect in every session also add:

```sh
export XCURSOR_THEME=posy-improved-universal-default
export XCURSOR_SIZE=32
```

**Extras** (after installing a theme):

```sh
tar -xf posys-improved-extras-linux-v2.0.0.tar.xz
./install.sh --extra beam/beam-free-center
# meme pack (opt-in, separate archive) works the same way:
# ./install.sh --extra hand/hand-wrong-finger-black
```

**Pick a size:** 1080p ≈ 24 · 1440p ≈ 32 · 4K ≈ 48 · huge displays /
accessibility ≈ 64+. Universal themes embed exact frames for all of these.


## 👀 See them

One table, everything visible: every Universal theme (click a name to download) plus the opt-in meme replacements. All preview grids: [`docs/showcase/generated/`](docs/showcase/generated/).

| Type | Theme | Preview |
|---|---|---|
| Original Universal | **Default** ([Linux](../../releases/download/v2.1.0/posys-original-universal-linux-default-v1.5.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-original-universal-windows-default-v1.5.0.zip)) | ![Default](docs/showcase/generated/original-default.png) |
| Original Universal | **Black** ([Linux](../../releases/download/v2.1.0/posys-original-universal-linux-black-v1.5.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-original-universal-windows-black-v1.5.0.zip)) | ![Black](docs/showcase/generated/original-black.png) |
| Original Universal | **Mono** ([Linux](../../releases/download/v2.1.0/posys-original-universal-linux-mono-v1.5.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-original-universal-windows-mono-v1.5.0.zip)) | ![Mono](docs/showcase/generated/original-mono.png) |
| Original Universal | **Mono Black** ([Linux](../../releases/download/v2.1.0/posys-original-universal-linux-mono-black-v1.5.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-original-universal-windows-mono-black-v1.5.0.zip)) | ![Mono Black](docs/showcase/generated/original-mono-black.png) |
| Original Universal | **Strokeless** ([Linux](../../releases/download/v2.1.0/posys-original-universal-linux-strokeless-v1.5.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-original-universal-windows-strokeless-v1.5.0.zip)) | ![Strokeless](docs/showcase/generated/original-strokeless.png) |
| Original Universal | **Default Left** ([Linux](../../releases/download/v2.1.0/posys-original-universal-linux-default-left-v1.5.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-original-universal-windows-default-left-v1.5.0.zip)) | ![Default Left](docs/showcase/generated/original-default-left.png) |
| Original Universal | **Black Point Outside** ([Linux](../../releases/download/v2.1.0/posys-original-universal-linux-black-point-outside-v1.5.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-original-universal-windows-black-point-outside-v1.5.0.zip)) | ![Black Point Outside](docs/showcase/generated/original-black-point-outside.png) |
| Original Universal | **Default 125&175%** ([Linux](../../releases/download/v2.1.0/posys-original-universal-linux-default-125-175-v1.5.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-original-universal-windows-default-125-175-v1.5.0.zip)) | ![Default 125&175%](docs/showcase/generated/original-default-125-175.png) |
| Original Universal | **Black 125&175%** ([Linux](../../releases/download/v2.1.0/posys-original-universal-linux-black-125-175-v1.5.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-original-universal-windows-black-125-175-v1.5.0.zip)) | ![Black 125&175%](docs/showcase/generated/original-black-125-175.png) |
| Original Universal | **Black Point Outside 125&175%** ([Linux](../../releases/download/v2.1.0/posys-original-universal-linux-black-point-outside-125-175-v1.5.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-original-universal-windows-black-point-outside-125-175-v1.5.0.zip)) | ![Black Point Outside 125&175%](docs/showcase/generated/original-black-point-outside-125-175.png) |
| Improved Universal | **Default** ([Linux](../../releases/download/v2.1.0/posys-improved-universal-linux-default-v2.0.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-improved-universal-windows-default-v2.0.0.zip)) | ![Default](docs/showcase/generated/default.png) |
| Improved Universal | **Black** ([Linux](../../releases/download/v2.1.0/posys-improved-universal-linux-black-v2.0.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-improved-universal-windows-black-v2.0.0.zip)) | ![Black](docs/showcase/generated/black.png) |
| Improved Universal | **Mono** ([Linux](../../releases/download/v2.1.0/posys-improved-universal-linux-mono-v2.0.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-improved-universal-windows-mono-v2.0.0.zip)) | ![Mono](docs/showcase/generated/mono.png) |
| Improved Universal | **Mono Black** ([Linux](../../releases/download/v2.1.0/posys-improved-universal-linux-mono-black-v2.0.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-improved-universal-windows-mono-black-v2.0.0.zip)) | ![Mono Black](docs/showcase/generated/mono-black.png) |
| Improved Universal | **Strokeless** ([Linux](../../releases/download/v2.1.0/posys-improved-universal-linux-strokeless-v2.0.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-improved-universal-windows-strokeless-v2.0.0.zip)) | ![Strokeless](docs/showcase/generated/strokeless.png) |
| Improved Universal | **Default Left** ([Linux](../../releases/download/v2.1.0/posys-improved-universal-linux-default-left-v2.0.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-improved-universal-windows-default-left-v2.0.0.zip)) | ![Default Left](docs/showcase/generated/default-left.png) |
| Improved Universal | **Black Point Outside** ([Linux](../../releases/download/v2.1.0/posys-improved-universal-linux-black-point-outside-v2.0.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-improved-universal-windows-black-point-outside-v2.0.0.zip)) | ![Black Point Outside](docs/showcase/generated/black-point-outside.png) |
| Improved Universal | **Mono Black Point Outside** ([Linux](../../releases/download/v2.1.0/posys-improved-universal-linux-mono-black-point-outside-v2.0.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-improved-universal-windows-mono-black-point-outside-v2.0.0.zip)) | ![Mono Black Point Outside](docs/showcase/generated/mono-black-point-outside.png) |
| Improved Universal | **Default 125&175%** ([Linux](../../releases/download/v2.1.0/posys-improved-universal-linux-default-125-175-v2.0.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-improved-universal-windows-default-125-175-v2.0.0.zip)) | ![Default 125&175%](docs/showcase/generated/default-125-175.png) |
| Improved Universal | **Black 125&175%** ([Linux](../../releases/download/v2.1.0/posys-improved-universal-linux-black-125-175-v2.0.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-improved-universal-windows-black-125-175-v2.0.0.zip)) | ![Black 125&175%](docs/showcase/generated/black-125-175.png) |
| Improved Universal | **Black Point Outside 125&175%** ([Linux](../../releases/download/v2.1.0/posys-improved-universal-linux-black-point-outside-125-175-v2.0.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-improved-universal-windows-black-point-outside-125-175-v2.0.0.zip)) | ![Black Point Outside 125&175%](docs/showcase/generated/black-point-outside-125-175.png) |
| Upgraded Universal | **Default** ([Linux](../../releases/download/v2.1.0/posys-upgraded-universal-linux-default-v2.1.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-upgraded-universal-windows-default-v2.1.0.zip)) | ![Default](docs/showcase/generated/upgraded-default.png) |
| Upgraded Universal | **Black** ([Linux](../../releases/download/v2.1.0/posys-upgraded-universal-linux-black-v2.1.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-upgraded-universal-windows-black-v2.1.0.zip)) | ![Black](docs/showcase/generated/upgraded-black.png) |
| Upgraded Universal | **Mono** ([Linux](../../releases/download/v2.1.0/posys-upgraded-universal-linux-mono-v2.1.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-upgraded-universal-windows-mono-v2.1.0.zip)) | ![Mono](docs/showcase/generated/upgraded-mono.png) |
| Upgraded Universal | **Mono Black** ([Linux](../../releases/download/v2.1.0/posys-upgraded-universal-linux-mono-black-v2.1.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-upgraded-universal-windows-mono-black-v2.1.0.zip)) | ![Mono Black](docs/showcase/generated/upgraded-mono-black.png) |
| Upgraded Universal | **Strokeless** ([Linux](../../releases/download/v2.1.0/posys-upgraded-universal-linux-strokeless-v2.1.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-upgraded-universal-windows-strokeless-v2.1.0.zip)) | ![Strokeless](docs/showcase/generated/upgraded-strokeless.png) |
| Upgraded Universal | **Default Left** ([Linux](../../releases/download/v2.1.0/posys-upgraded-universal-linux-default-left-v2.1.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-upgraded-universal-windows-default-left-v2.1.0.zip)) | ![Default Left](docs/showcase/generated/upgraded-default-left.png) |
| Upgraded Universal | **Black Point Outside** ([Linux](../../releases/download/v2.1.0/posys-upgraded-universal-linux-black-point-outside-v2.1.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-upgraded-universal-windows-black-point-outside-v2.1.0.zip)) | ![Black Point Outside](docs/showcase/generated/upgraded-black-point-outside.png) |
| Upgraded Universal | **Mono Black Point Outside** ([Linux](../../releases/download/v2.1.0/posys-upgraded-universal-linux-mono-black-point-outside-v2.1.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-upgraded-universal-windows-mono-black-point-outside-v2.1.0.zip)) | ![Mono Black Point Outside](docs/showcase/generated/upgraded-mono-black-point-outside.png) |
| Upgraded Universal | **Default 125&175%** ([Linux](../../releases/download/v2.1.0/posys-upgraded-universal-linux-default-125-175-v2.1.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-upgraded-universal-windows-default-125-175-v2.1.0.zip)) | ![Default 125&175%](docs/showcase/generated/upgraded-default-125-175.png) |
| Upgraded Universal | **Black 125&175%** ([Linux](../../releases/download/v2.1.0/posys-upgraded-universal-linux-black-125-175-v2.1.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-upgraded-universal-windows-black-125-175-v2.1.0.zip)) | ![Black 125&175%](docs/showcase/generated/upgraded-black-125-175.png) |
| Upgraded Universal | **Black Point Outside 125&175%** ([Linux](../../releases/download/v2.1.0/posys-upgraded-universal-linux-black-point-outside-125-175-v2.1.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-upgraded-universal-windows-black-point-outside-125-175-v2.1.0.zip)) | ![Black Point Outside 125&175%](docs/showcase/generated/upgraded-black-point-outside-125-175.png) |
| Meme (replacement) | **hand-wrong-finger** (replaces `hand`) ([Linux](../../releases/download/v2.1.0/posys-meme-extras-linux-v2.1.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-meme-extras-windows-v2.1.0.zip)) | ![hand/hand-wrong-finger](docs/showcase/generated/meme/improved-hand-wrong-finger.png) |
| Meme (replacement) | **hand-wrong-finger-left** (replaces `hand`) ([Linux](../../releases/download/v2.1.0/posys-meme-extras-linux-v2.1.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-meme-extras-windows-v2.1.0.zip)) | ![hand/hand-wrong-finger-left](docs/showcase/generated/meme/improved-hand-wrong-finger-left.png) |
| Meme (replacement) | **hand-wrong-finger-black** (replaces `hand`) ([Linux](../../releases/download/v2.1.0/posys-meme-extras-linux-v2.1.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-meme-extras-windows-v2.1.0.zip)) | ![hand/hand-wrong-finger-black](docs/showcase/generated/meme/improved-hand-wrong-finger-black.png) |
| Meme (replacement) | **person-wrong-finger-default** (replaces `person`) ([Linux](../../releases/download/v2.1.0/posys-meme-extras-linux-v2.1.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-meme-extras-windows-v2.1.0.zip)) | ![person/person-wrong-finger-default](docs/showcase/generated/meme/improved-person-wrong-finger-default.png) |
| Meme (replacement) | **person-wrong-finger-mono** (replaces `person`) ([Linux](../../releases/download/v2.1.0/posys-meme-extras-linux-v2.1.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-meme-extras-windows-v2.1.0.zip)) | ![person/person-wrong-finger-mono](docs/showcase/generated/meme/improved-person-wrong-finger-mono.png) |
| Meme (replacement) | **person-wrong-finger-mono-black** (replaces `person`) ([Linux](../../releases/download/v2.1.0/posys-meme-extras-linux-v2.1.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-meme-extras-windows-v2.1.0.zip)) | ![person/person-wrong-finger-mono-black](docs/showcase/generated/meme/improved-person-wrong-finger-mono-black.png) |
| Meme (replacement) | **person-wrong-finger-black** (replaces `person`) ([Linux](../../releases/download/v2.1.0/posys-meme-extras-linux-v2.1.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-meme-extras-windows-v2.1.0.zip)) | ![person/person-wrong-finger-black](docs/showcase/generated/meme/improved-person-wrong-finger-black.png) |
| Meme (replacement) | **pin-wrong-finger-default** (replaces `pin`) ([Linux](../../releases/download/v2.1.0/posys-meme-extras-linux-v2.1.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-meme-extras-windows-v2.1.0.zip)) | ![pin/pin-wrong-finger-default](docs/showcase/generated/meme/improved-pin-wrong-finger-default.png) |
| Meme (replacement) | **pin-wrong-finger-mono** (replaces `pin`) ([Linux](../../releases/download/v2.1.0/posys-meme-extras-linux-v2.1.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-meme-extras-windows-v2.1.0.zip)) | ![pin/pin-wrong-finger-mono](docs/showcase/generated/meme/improved-pin-wrong-finger-mono.png) |
| Meme (replacement) | **pin-wrong-finger-mono-black** (replaces `pin`) ([Linux](../../releases/download/v2.1.0/posys-meme-extras-linux-v2.1.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-meme-extras-windows-v2.1.0.zip)) | ![pin/pin-wrong-finger-mono-black](docs/showcase/generated/meme/improved-pin-wrong-finger-mono-black.png) |
| Meme (replacement) | **pin-wrong-finger-black** (replaces `pin`) ([Linux](../../releases/download/v2.1.0/posys-meme-extras-linux-v2.1.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-meme-extras-windows-v2.1.0.zip)) | ![pin/pin-wrong-finger-black](docs/showcase/generated/meme/improved-pin-wrong-finger-black.png) |

Classic wrinkdater-era showcase images: [`docs/showcase/`](docs/showcase/).

## ⬇️ Download (Linux)


Every per-theme archive (148 assets total) is on the [v2.1.0 release page](../../releases/tag/v2.1.0) — or use the per-theme links in the preview tables above.

### Download by display scaling (100% / 125% / 175%)

Posy ships **combined 125&175% sets**: one theme whose frames are pre-scaled
so both Windows fractional scalings land on exact pixels. Universal flavors
include these bucket themes and cover every scale with exact-size frames;
they are recommended for most people. Legacy per-theme bucket sets remain
available for exact-authenticity setups.

**100% scaling** is covered by any Universal theme above (exact frames at every size).


**125% & 175% scaling** — bucket themes (included in Universal all-in-ones; Legacy per-theme sets also available):

| Theme | Original | Improved | Upgraded |
|---|---|---|---|
| Default 125&175% | [Linux](../../releases/download/v2.1.0/posys-original-linux-default-125-175-v1.5.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-original-windows-default-125-175-v1.5.0.zip) | [Linux](../../releases/download/v2.1.0/posys-improved-linux-default-125-175-v2.0.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-improved-windows-default-125-175-v2.0.0.zip) | [Linux](../../releases/download/v2.1.0/posys-upgraded-linux-default-125-175-v2.1.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-upgraded-windows-default-125-175-v2.1.0.zip) |
| Black 125&175% | [Linux](../../releases/download/v2.1.0/posys-original-linux-black-125-175-v1.5.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-original-windows-black-125-175-v1.5.0.zip) | [Linux](../../releases/download/v2.1.0/posys-improved-linux-black-125-175-v2.0.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-improved-windows-black-125-175-v2.0.0.zip) | [Linux](../../releases/download/v2.1.0/posys-upgraded-linux-black-125-175-v2.1.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-upgraded-windows-black-125-175-v2.1.0.zip) |
| Black Point Outside 125&175% | [Linux](../../releases/download/v2.1.0/posys-original-linux-black-point-outside-125-175-v1.5.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-original-windows-black-point-outside-125-175-v1.5.0.zip) | [Linux](../../releases/download/v2.1.0/posys-improved-linux-black-point-outside-125-175-v2.0.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-improved-windows-black-point-outside-125-175-v2.0.0.zip) | [Linux](../../releases/download/v2.1.0/posys-upgraded-linux-black-point-outside-125-175-v2.1.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-upgraded-windows-black-point-outside-125-175-v2.1.0.zip) |

### Which edition is for me?

| Flavor | Artwork | Sizes | Pick when | Download (all-in-one) |
|---|---|---|---|---|
| **Original** | Posy's v1.5 exactly as shipped (tailed pointer, his hotspots) | Legacy 32–128 px (+ 125&175% sets) | You want the authentic upstream set | [Linux](../../releases/download/v2.1.0/posys-original-linux-v1.5.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-original-windows-v1.5.0.zip) |
| **Original Universal** | Same Posy artwork | Universal ladder 16–256 px (includes bucket themes) | Purist + crisp at any DPI | [Linux](../../releases/download/v2.1.0/posys-original-universal-linux-v1.5.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-original-universal-windows-v1.5.0.zip) |
| **Improved** | Wrinkdater rebased on v1.5: tail-less pointers, corrected hotspots & colors, outline-style alt/forbidden/help, black-filled hand/move in Black schemes, pin/person in every scheme | Legacy 32–128 px (+ 125&175% sets) | You want the refined set at classic sizes | [Linux](../../releases/download/v2.1.0/posys-improved-linux-v2.0.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-improved-windows-v2.0.0.zip) |
| **Improved Universal ⭐** | Same Improved artwork | Universal ladder 16–256 px (includes bucket themes) | Refined and crisp at any size | [Linux](../../releases/download/v2.1.0/posys-improved-universal-linux-v2.0.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-improved-universal-windows-v2.0.0.zip) |
| **Upgraded** | Improved plus updated Left beam/precise designs and a complete Strokeless set (derived strokeless-style pin/person) | Legacy 32–128 px (+ 125&175% sets) | You want Improved refinements with current Left/precise art and full Strokeless coverage | [Linux](../../releases/download/v2.1.0/posys-upgraded-linux-v2.1.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-upgraded-windows-v2.1.0.zip) |
| **Upgraded Universal ⭐** | Same Upgraded artwork | Universal ladder 16–256 px (includes bucket themes) | Most people — Upgraded refinements and crisp at any size | [Linux](../../releases/download/v2.1.0/posys-upgraded-universal-linux-v2.1.0.tar.xz) · [Windows](../../releases/download/v2.1.0/posys-upgraded-universal-windows-v2.1.0.zip) |

Extras packs (all editions): [Linux original](../../releases/download/v2.1.0/posys-original-extras-linux-v1.5.0.tar.xz) · [Linux improved](../../releases/download/v2.1.0/posys-improved-extras-linux-v2.0.0.tar.xz) · [Linux upgraded](../../releases/download/v2.1.0/posys-upgraded-extras-linux-v2.1.0.tar.xz) · [Windows original](../../releases/download/v2.1.0/posys-original-extras-windows-v1.5.0.zip) · [Windows improved](../../releases/download/v2.1.0/posys-improved-extras-windows-v2.0.0.zip) · [Windows upgraded](../../releases/download/v2.1.0/posys-upgraded-extras-windows-v2.1.0.zip)


## 🪟 Download & install (Windows)


All-in-one Windows archives are in the [Which edition](#which-edition-is-for-me) table above; per-theme zips follow the same naming as Linux (`posys-<flavor>-windows-<theme>-<version>.zip`).

**Install:**

1. Unzip the archive.
2. Open the theme folder of your choice.
3. Right-click `_install.inf` → **Install**.
4. Open Mouse Pointer settings (Settings → Personalization → Themes → Mouse
   pointer, or search "Mouse pointer settings") and select the new scheme.

## ❓ FAQ

**Cursor looks blurry / wrong size?** You're probably on a Legacy theme
where your size falls between frames. Switch to the Universal flavor.

**Uninstall?** Delete `~/.icons/posy-*` (and `~/.local/share/icons/posy-*`),
then re-select your previous theme in settings.

## Credits & license

- Original design & artwork: **Posy (Michiel de Boer)** — [michieldb.nl/other/cursors](http://www.michieldb.nl/other/cursors/)
- Improved lineage: **wrinkdater** — hotspots, pin/person roles, recolors,
  Mono Black Point Outside, extras (full merge record in [`MERGE.md`](MERGE.md))
- Left-handed theme: **Neil Munck** · Unintrusive beam: **Jens-3302**
- Linux ports, DPI ladder, packaging: this repository — see [`CHANGELOG.md`](CHANGELOG.md)

License: **[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/deed.en)**
(Attribution-NonCommercial) — free to use, change and distribute for
non-commercial use. See [`LICENSE`](LICENSE). Contributors working on the
codebase: start with [`AGENTS.md`](AGENTS.md).
