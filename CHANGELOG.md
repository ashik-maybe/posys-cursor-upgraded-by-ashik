# Changelog

## v2.1.0 — Upgraded edition (2026)
- Added **Upgraded** edition: built on Improved with targeted refinements.
  Left-handed beam and precise designs updated to current artwork; Strokeless
  completed to the full role set with derived strokeless-style pin and person.
- **Universal DPI ladder expanded**: Universal flavors in all editions now
  include the 125&175% bucket themes, so a single Universal package covers
  fractional scaling sets alongside the full ladder.
- Release packaging expanded to 152 archives (76 Linux, 76 Windows) across
  Original, Improved, and Upgraded (Legacy and Universal), including extras
  and meme packs for each edition. Single release tag **v2.1.0**.

## v2.0.0 — this fork (`restructure/onepointfive`, ultimate restructure)
- Standardized repository: sole source trees under `sources/original` and
  `sources/improved`, canonical role filenames, generated output in `dist/`.
- Dual editions, both based on upstream **Posy v1.5**:
  - **Original** — Posy's artwork untouched (Pristine) and as Universal DPI.
  - **Improved** — wrinkdater's improvements (hotspots, pin/person roles,
    recolors, tail-less pointers) rebased onto v1.5, in Legacy sizes and
    as Universal DPI. Full decision record in `MERGE.md`.
- **Universal DPI ladder**: every cursor built at 16–256 px (animated to
  128 px) so any screen resolution / fractional scaling / Linux cursor
  size has an exact-size frame. Derived from the largest embedded frames;
  hotspots scaled per size (Posy's for Original, wrinkdater's corrected
  values for Improved).
- Linux-first releases: all-in-one + per-theme `.tar.xz` archives and
  extras packs for all four flavors, built reproducibly in a container
  (`Containerfile` → `tools/build.py`, no more PowerShell/win2xcur needed).
- Unified `tools/install.sh` (X11 + Wayland auto-detection) replaces
  `x11_install.sh` / `wl_install.sh` / `linux_install.sh`.
- Union of both authors' Extras (tailed/notail pointers, beam & precise
  variants, skin-tone hands, Max-128 animations). The "wrong finger"
  hand/pin/person novelties are separated into opt-in `*-meme-extras-*`
  packs, excluded from the main extras.
- Strokeless and Black Point Outside 125&175% schemes restored from
  upstream v1.5; Mono Black Point Outside retained from the Improved lineage.

## wrinkdater — Improved lineage (based on upstream pre-v1.5)

### v1.92 (2025-04-25)
- Added Wrong Finger cursors for pin and person in Extras.

### v1.91 (2025-02-07)
- Fixed colors for help.cur in Default, Mono, Default for 125&175% scales and Default Left schemes.

### v1.9 (2025-01-23)
- Added Unintrusive beam by Jens-3302 and fixed it in Extras;
- Added Unintrusive Negative beam in Extras;
- Fixed vertical cursor in Default, Mono and Left schemes;
- Added Left Wrong Finger hand and Tailed Left pointer in Extras.

### v1.8 (2024-11-05)
- Added Default Left scheme (meant for the left handed) by Neil Munck;
- Added 125&175% variants of Default and Black schemes;
- Added 125&175% variants of Default and Black cursors with tail in Extras;
- Added Black Point Outside and Mono Black Point Outside schemes;
- Added Black Point Outside cursor with tail in Extras;
- Returned Max 128 versions for animated cursors in Extras;
- Fixed hot spots (clickpoints) for all cursors.

### v1.7 (2022-11-17)
- Verified compatibility with Windows 11;
- Improved installation script with the subsequent appearance of the cursor settings window;
- Added some new cursors in Extras.

### v1.6 (2022-05-24)
- Returned two cursors in Extras: default/black cursors with tail.

### v1.5 (2022-05-11)
- Added new cursors: pin black, person black and mono forbidden;
- Changed stroke color for forbidden cursor standard scheme.

### v1.4 (2021-11-08)
- Added pin and person pointers to .inf installers for original scale schemes;
- Removed strokeless scheme and some extra pointers;
- Removed tail from all cursors;
- Added new cursors: white alt, mono person black, mono pin black, black hand wrong finger.

## Posy (Michiel de Boer) — upstream lineage

### v1.5 (2026-10-06)
- Fixed a 'lost' white pixel in the second largest scaling size of "Posy size NS".
- Replaced the old Beam and Precise with better ones; old designs moved to Extras.
- Added "Posy's Cursor Black Point Outside for 125 and 175 percent".

### v1.4 (2022-05-08)
- Added Posy Black Point Outside: the click-point in this black version is on the tip of the white outline.
- Added extra Zip with Default Left.

### v1.3 (2020-06-01)
- Replaced a faulty cursor file in the 'All Posy's cursors' zip file (thanks Corey!).

### v1.2 (2020-03-01)
- Added 'Posy precise v2' and 'Posy beam Free Center' to the extra cursors.

### v1.1 (2018-11-16)
- Improved the 125% scaling cursor sets to include 175% scaling correction as well.
