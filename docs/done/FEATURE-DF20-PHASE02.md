# FEATURE-DF20-PHASE02 — Calendar, progress and stack shapes

## Summary

The Enigma.WorkTracker variants are complete: three more shapes in the six palettes bring
`Apps/work-tracker/` to 36 SVGs and its `preview.html` section to six rows, ready for the user's pick.

- **D Calendar:** a calendar page on two rings, a shade header and six days. The due day is in the accent
  with a tick.
- **E Progress:** a ring three quarters done in main over a shade track, round a large accent tick.
- **F Stack:** project, topic and task as three stacked cards (deep, shade, main). The front task card
  carries an accent badge with a tick and two lines.

Like A–C, none of them paints in the tile's colour, so `export.py`'s `tile_free` takes any pick unchanged.

## Files/modules touched

- Modified: `Apps/generate.py`, `Apps/preview.html`
- Created: `Apps/work-tracker/work-tracker-{D,E,F}{1..6}.svg` (18 files)
- Created: `docs/done/FEATURE-DF20-PHASE02.md`; modified: `docs/roadmap.md`, `docs/plan/FEATURE-DF20.md`

## Deviations & follow-ups

- None from the plan.
- **Legibility at 16–32 px** (on the tile, and fitted without it on light and dark, pixels ×4):
  - Calendar: at 32 px the rings, the header, the grid and the accent day read; at 16 px the grid becomes a
    light texture. The accent day is still a spot of colour.
  - Progress: the boldest of the six. The ring and the tick read at 16 px, even without the tile.
  - Stack: at 32 px the three layers and the badge read. At 16–24 px the layered top can read as a box lid,
    so it is the most ambiguous of the six at small sizes.
- **The six side by side at 32 px:** each silhouette is distinct: clipboard, board, rail with bubbles,
  calendar, ring, stacked cards. The contact sheets are in the scratchpad (`final-all-overview.png`,
  `final-all-zoom.png`).
- Next step (the user's): pick a variant, then ask for the finals. That means a `CHOSEN` row in
  `export.py`, a grid-drawn small drawing for 16–32 px, and `final3/work-tracker/` with the SVGs, PNG
  frames and `.ico`.

## Build/test evidence

No build step or test suite; nothing to build or test. Baseline: see `docs/done/FEATURE-DF20-PHASE01.md`.
Checks by scratchpad scripts (not committed):

- **First run** (before any fix): every criterion passed. The visual review then found the ticks on the
  accent badges, drawn in main, almost invisible in Sky & Mint (3). They are now drawn in deep, and the
  calendar's tick is larger. That was a design change, not a fix cycle.
- **AC1:** 36 files `work-tracker-{A..F}{1..6}.svg`. Each parses as XML, has view box `0 0 256 256` and
  the tile rect first, and carries the comment `WT-<L><N>: Enigma.WorkTracker, <shape>, <palette>`.
- **AC2:** for D–F as for A–C: no tile colour past the tile rect, no forbidden element, only the palette's
  colours, and `export.tile_free(draw, p) == draw(p)`.
- **AC2 (size):** box of pixels with alpha ≥ 128 at 1024 px: Calendar 44..212 × 40..216 (longest 176),
  Progress 46..210 × 46..210 (164), Stack 44..212 × 40..216 (176). All lie within 32..224 and are
  160–192 long.
- **AC3:** `preview.html` has the `work-tracker` section with 6 rows and 36 cells, the Family column
  `WT-A1`…`WT-A6`, the nav link, and the lead "270 variants for 10 applications". The `·` are UTF-8.
- **AC4:** the 234 other variants are byte-identical to `main`'s, line endings aside. The 18 A–C files
  are byte-identical to PHASE01's. The changed paths stay within `Apps/generate.py`, `Apps/preview.html`,
  `Apps/work-tracker/` and `docs/`.
- **AC5:** contact sheets of all six shapes, as above.

## Decisions taken at build time

| Question | Chosen | Why | Alternatives rejected |
|---|---|---|---|
| Calendar days | Six light days in a 3 × 2 grid, 36 units each | Big enough to read as a grid at 32 px; the due day fits a tick | A 4 × 3 grid of 26-unit days (the accent day too small for its tick) |
| Calendar rings | Light, poking 16 units above the page | Read against the shade header and the tile | Deep (lost on the header) |
| Tick on accent badges | Deep | Main on accent nearly vanished in Sky & Mint (3); deep is darker than the accent in every palette | Main; light (low contrast on Mint & Pink's accent) |
| Progress amount | Three quarters, from the top round to the left, round caps | Reads as "almost done" at a glance; the gap shows the track | A full ring (no progress to read) |
| Stack colours | Back deep, middle shade, front main | Darker behind, so the layers read as depth | All main (one blob) |
| Documentation sweep | No edit: no README, CHANGELOG or CLAUDE.md | — | — |
