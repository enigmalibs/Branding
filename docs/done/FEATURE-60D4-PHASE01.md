# FEATURE-60D4-PHASE01 — Padlock, key pair and cipher block

## Summary

Enigma.Core joins the icon variants. `generate.py` has a `core` entry (prefix `CO`) with its first three
shapes, each in the six palettes: 18 SVGs in `Apps/core/`, plus its section, navigation link and Family
column in `preview.html`. The shapes come from what the library does:

- **A Padlock** (the Family shape): encryption, and the library as a whole. The keyhole sits on an accent
  disc and is cut out of the disc and the body.
- **B Key pair:** RSA's two keys, crossed. The public key, in the accent, passes over the private one.
- **C Cipher block:** AES's state, sixteen bytes in a 4 × 4 square. The diagonal that ShiftRows gathers into
  one column is in the accent; the bytes above it are main, those below it shade.

None of the three paints in the tile's colour, so `export.py`'s `tile_free` takes any of them unchanged.

## Files/modules touched

- Modified: `Apps/generate.py`, `Apps/preview.html`
- Created: `Apps/core/core-{A,B,C}{1..6}.svg` (18 files)
- Created: `docs/done/FEATURE-60D4-PHASE01.md`; modified: `docs/roadmap.md`, `docs/plan/FEATURE-60D4.md`

## Deviations & follow-ups

- None from the plan.
- **Legibility at 16–32 px** (on the tile, and without it on light and dark):
  - Padlock: the clearest of the three. At 16 px the lock and its accent disc read; the keyhole blurs.
  - Key pair: at 32 px both keys, their bows and teeth read. At 16 px it is a two-coloured cross with two
    rings; the teeth merge.
  - Cipher block: at 32 px the sixteen cells and the diagonal read. At 16 px the gaps blur, and the accent
    diagonal carries it.
  - The pick gets a grid-drawn small drawing for 16–32 px at export.

## Build/test evidence

No build step or test suite; nothing to build or test. Checks by scratchpad scripts (not committed):

- **Run baseline** (at `da39aab`, the starting `HEAD`, in a scratch copy): `generate.py` regenerated the 342
  variant SVGs and `preview.html` byte-identically. No pre-existing failure or warning to carry.
- **First run:** AC3 failed for Key pair (box 22.75..233.25, longest 210.5): the teeth stuck out. Fix cycle 1
  shortened the shafts; every criterion then passed.
- **AC1, AC2:** the 18 files parse, with the view box, tile rect and comment as planned; no tile colour past
  the tile rect, only the allowed elements and each palette's colours;
  `export.tile_free(draw, p) == draw(p)` for all 18.
- **AC3** (`export.visible_bounds`, the same box in all six palettes): Padlock 48..208 × 32..220 (longest
  188), Key pair 34.75..221.25 × 44.25..213.75 (186.5), Cipher block 37..219 × 37..219 (182).
- **AC4:** the `core` section has 3 rows and 18 cells; the `Core` link, `CO-A1`…`CO-A6` in the Family rows and
  "360 variants for 13 applications" are there; the six `·` are UTF-8.
- **AC5:** the 496 other files under `Apps/` (variants, `export.py`, `final3/`) are byte-identical to the
  baseline; changed paths stay within the four allowed.
- **AC6:** contact sheets in the scratchpad: the six palettes, Soft at 64 to 16 px on the tile and without it
  on light and dark, and zooms of 32 and 16 px.

## Decisions taken at build time

| Question | Chosen | Why | Alternatives rejected |
|---|---|---|---|
| Padlock's accent | A disc round the keyhole | One bold spot that survives at 16 px | An accent shackle; an accent keyhole (a few pixels) |
| Which key is in the accent | The public one, on top | It is the one you hand out | The private one |
| Where the keys cross | A gap in the private key's shaft | Reads as "over" without tile-coloured paint | An outline in the tile's colour; no gap (the two merge) |
| Colours round the diagonal | Main above, shade below | Gives the square depth and frames the diagonal | One colour (close to Launchpad's app grid) |
| Documentation sweep | No edit: the repository has no README, CHANGELOG, CLAUDE.md or AGENTS.md | — | — |
