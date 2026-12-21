# FEATURE-6B94-PHASE01 — Flowchart, shapes and selection

## Summary

Enigma.Draw joins the application icon variants. `generate.py` has a `draw` entry (prefix `DR`) with its
first three shapes, each in the six palettes. That makes 18 SVGs in `Apps/draw/`, plus the application's
section, navigation link and Family column in `preview.html`:

- **A Flowchart** (the draft's required shape, and the Family shape): a start terminator, an arrow down to a
  decision diamond in the accent, which branches by elbow connectors to two process steps.
- **B Shapes:** the shape palette's basics overlapping. A rounded square (shade) is behind a circle (main),
  and a rounded triangle in the accent is in front.
- **C Selection:** a circle in its selection frame, with eight resize handles (light, with a rim of shade)
  and the rotate handle above in the accent.

None of the three paints in the tile's colour, so `export.py`'s `tile_free` takes any of them unchanged.

## Files/modules touched

- Modified: `Apps/generate.py`, `Apps/preview.html`
- Created: `Apps/draw/draw-{A,B,C}{1..6}.svg` (18 files)
- Created: `docs/done/FEATURE-6B94-PHASE01.md`; modified: `docs/roadmap.md`, `docs/plan/FEATURE-6B94.md`

## Deviations & follow-ups

- None from the plan.
- **Legibility at 16–32 px** (on the tile, and without it on light and dark, pixels ×4):
  - Flowchart: at 32 px the terminator, the accent diamond, the two branches and the steps read. At 24 px
    the arrowheads merge into their lines. At 16 px it is a bar over an accent diamond over two blocks: the
    accent diamond carries it.
  - Shapes: the boldest of the three. The square, circle and triangle still read at 16 px.
  - Selection: at 32 px the frame and the eight handles read. At 16 px the handles merge into a dotted ring
    round the circle, and the accent rotate dot stays.
  - Whichever shape is picked gets a grid-drawn small drawing for 16–32 px at export (FEATURE-BF15 practice).
- **Next step (the user's):** pick a variant once PHASE02 adds shapes D–F, then ask for the finals in
  `final3/draw/`.

## Build/test evidence

No build step or test suite; nothing to build or test. Checks by scratchpad scripts (not committed):

- **Run baseline** (taken at `274cf58`, the starting `HEAD`, in a scratch copy; the run branch's planning
  commit `1f97b86` adds only `docs/`): `generate.py` regenerated the 270 variant SVGs and `preview.html`
  byte-identically. No pre-existing failure or warning to carry.
- **First run** (before any fix): AC3 failed for Selection. Its handles' rims took the box to 33..227.5
  (longest 194.5). The frame was shrunk from 136 to 132 units and moved up 4. That was fix cycle 1, and
  every criterion then passed.
- **AC1:** 18 files `draw-{A,B,C}{1..6}.svg`. Each parses as XML, has view box `0 0 256 256` and the tile
  rect first, and carries the comment `DR-<L><N>: Enigma.Draw, <shape>, <palette>`.
- **AC2:** past the tile rect, no `#1E1F22`. No `mask`, `clipPath`, gradient, `filter`, `pattern`, `use`,
  `text` or `image`. Each file uses only its palette's colours. `export.tile_free(draw, p) == draw(p)` for
  all 18.
- **AC3:** rendered without the tile at 1024 px by `rsvg-convert` (`export.visible_bounds`), the box of
  pixels with alpha ≥ 128 is: Flowchart 36..220 × 36..220 (longest 184), Shapes 38..220 × 42..220 (182),
  Selection 48.5..207.5 × 33..219.5 (186.5). The box is the same in all six palettes. All lie within 32..224
  and are 160–192 long.
- **AC4:** `preview.html` has the `draw` section with 3 rows and 18 cells, the `Draw` nav link, `DR-A1`…
  `DR-A6` in the six Family rows, and the lead "288 variants for 11 applications". The six `·` are UTF-8
  (`C2 B7`), with no stray `B7`.
- **AC5:** the 270 existing variant SVGs are byte-identical to the baseline regeneration. The changed paths
  are `Apps/generate.py`, `Apps/preview.html`, `Apps/draw/` and `docs/` only; `export.py` and `final3/` are
  untouched.
- **AC6:** contact sheets in the scratchpad: the six palettes at 128 px, Soft at 64/32/24/16 px, tile-free
  on light and dark at 64/32/16 px, and ×4 zooms of 32/16 px. Each silhouette reads at 32 px (notes above).

## Decisions taken at build time

| Question | Chosen | Why | Alternatives rejected |
|---|---|---|---|
| Connector colour (Flowchart) | Shade, 12 units wide, with filled heads | First pass in light vanished without the tile on a light desktop, which is how the finals are shown | Light (invisible on light); main (merges with the steps) |
| Flowchart branches | Elbow connectors from the diamond's side corners down to the steps | Enigma.Draw's orthogonal routing; two branches make a decision read as one | Straight diagonals; a single path with no branch |
| Shape colours (Shapes) | Square shade, circle main, triangle accent, back to front | First pass had a light square, which vanished on a light desktop; darker behind reads as depth | Light square; all shapes apart, not overlapping (reads as a generic "categories" glyph) |
| Triangle corners | Rounded by a stroke of its own colour, `stroke-linejoin="round"` | Matches the siblings' rounded corners in one element | A path with arcs at each corner (more geometry, same look) |
| Selected shape | A circle | Contrasts with the square frame, so frame and shape don't merge | A rounded rectangle (reads as a crop or resize glyph) |
| Handles and frame | Light handles with a shade rim; frame and stem in shade | First pass in light vanished without the tile on a light desktop | Light only; accent handles (the accent is kept for the one highlight) |
| `arrow_head` helper | `arrow_head(x, y, dx, dy, length, half, color)` in `generate.py` | Used three times here; ready for PHASE02's connectors | Inline polygons |
| Documentation sweep | No edit: no README, CHANGELOG, CLAUDE.md or AGENTS.md; the new entry's descriptions are the preview's text | — | — |
