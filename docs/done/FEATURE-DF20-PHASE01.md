# FEATURE-DF20-PHASE01 — Checklist, board and timeline shapes

## Summary

Enigma.WorkTracker joins the application icon variants. `generate.py` has a `work-tracker` entry (prefix
`WT`) with its first three shapes, each in the six palettes. That makes 18 SVGs in `Apps/work-tracker/`,
plus the application's section, navigation link and Family column in `preview.html`:

- **A Checklist:** a clipboard with a light sheet of three task rows. Two are ticked in the accent, the last
  box is still open. The clip's eye is cut out of the clip.
- **B Board:** a Kanban board of three columns of light cards. An accent card moves from the second column
  to the third, tilted and lifted off the board by a rim of main.
- **C Timeline:** a topic's follow-ups as speech bubbles on alternate sides of a rail, each pointing at its
  node. The latest, at the top, is in the accent.

None of the three paints in the tile's colour, so `export.py`'s `tile_free` takes any of them unchanged.
`generate.py` now writes its files as UTF-8 explicitly.

## Files/modules touched

- Modified: `Apps/generate.py`, `Apps/preview.html`
- Created: `Apps/work-tracker/work-tracker-{A,B,C}{1..6}.svg` (18 files)
- Created: `docs/done/FEATURE-DF20-PHASE01.md`; modified: `docs/roadmap.md`, `docs/plan/FEATURE-DF20.md`

## Deviations & follow-ups

- **Board cards.** The plan did not fix the card counts. The second column holds one card, not two: its
  second card is the accent one on the move.
- **Legibility at 16–32 px** (on the tile, and fitted without it on light and dark, pixels ×4):
  - Checklist: at 32 px the clip, the sheet and both ticks read; at 24 px the ticks become two accent marks;
    at 16 px it is a clipboard silhouette with a light sheet. The rows merge.
  - Board: at 32 px the three columns and the accent card read; at 16–24 px the accent block still stands
    out on the board.
  - Timeline: at 32 px the rail and three bubbles read; at 16 px the rail is 1 px and the bubbles are blobs.
    This is the weakest of the three at small sizes.
  - Whichever shape is picked gets a grid-drawn small drawing for 16–32 px at export (FEATURE-BF15 practice).
- **Palette contrast:** in Mint & Pink (5) the checklist's main rows on the light sheet have low contrast.
  This comes from the palette and is the same in the siblings' pages (e.g. `HC-A5`).

## Build/test evidence

No build step or test suite; nothing to build or test. Checks by scratchpad scripts (not committed):

- **Run baseline** (taken at `b8bdf9e`, the starting `HEAD`, in a scratch copy; the run branch's planning
  commit `9b78c00` adds only `docs/`): `generate.py` regenerated the 234 variant SVGs and `preview.html`
  identically, line endings aside. No pre-existing failure or warning to carry.
- **AC1:** 18 files `work-tracker-{A,B,C}{1..6}.svg`. Each parses as XML, has view box `0 0 256 256` and
  the tile rect first, and carries the comment `WT-<L><N>: Enigma.WorkTracker, <shape>, <palette>`.
- **AC2:** past the tile rect, no `#1E1F22`. No `mask`, `clipPath`, gradient, `filter`, `pattern`, `use`,
  `text` or `image`. Each file uses only its palette's colours. `export.tile_free(draw, p) == draw(p)` for
  all 18.
- **AC3:** rendered without the tile at 1024 px (headless Edge 156), the box of pixels with alpha ≥ 128 is:
  Checklist 54..202 × 36..220 (longest 184), Board 36..220 × 52..204 (184), Timeline 36..220 × 40..216
  (184). All lie within 32..224 and are 160–192 long.
- **AC4:** `preview.html` has the `work-tracker` section with 3 rows and 18 cells, the `WorkTracker` nav
  link, `WT-A1`…`WT-A6` in the six Family rows, and the lead "252 variants for 10 applications". The six
  `·` are UTF-8 (`C2 B7`), with no stray `B7`. Screenshot of the page checked.
- **AC5:** the 234 existing variant SVGs are byte-identical to `main`'s, line endings aside. The changed
  paths are `Apps/generate.py`, `Apps/preview.html`, `Apps/work-tracker/` and `docs/` only; `export.py`
  and `final3/` are untouched.
- **AC6:** contact sheets in the scratchpad: every palette at 128 px, Soft at 64/48/32/24/16 px, and ×4
  pixel zooms of 32/24/16 px. Each shape's silhouette reads at 32 px (notes above).

## Decisions taken at build time

| Question | Chosen | Why | Alternatives rejected |
|---|---|---|---|
| Board's moving card | 50 × 42 accent card, tilted −10°, on a 6-unit rim of main | First pass (40 × 30, no rim) was lost among the light cards; the rim separates it from the columns without tile paint | `paint-order="stroke"` (weaker support outside browsers); a tile-coloured outline (not export-ready) |
| Timeline entries | Speech bubbles pointing at their nodes; rail in shade | First pass (cards on connectors) read as a flowchart; bubbles say "follow-up: call, meeting, note" | Rail on the left with rows (too close to `GC-D` History) |
| Bubble pointer | A subpath of the bubble's path, overlapping it by 2 units and turning the same way | Fills as one shape under nonzero: no seam, no hole | Separate triangle element (seam at the joint) |
| Latest follow-up | At the top, in the accent, without text lines | Newest first, as in the app's timeline; the accent at the top right like the siblings' highlights | At the bottom |
| Checklist's open task | A main outline box (stroke 6) | Reads as an unchecked checkbox next to the ticks | A filled square (reads as a bullet) |
| Tick helper | `tick(x, y, size, color, width)` in `generate.py` | Used twice here; ready for the later shapes | Inline path strings |
| Documentation sweep | No edit: no README, CHANGELOG or CLAUDE.md; the new entry's descriptions are the preview's text | — | — |
