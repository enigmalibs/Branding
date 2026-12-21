# FEATURE-6B94-PHASE02 — Pencil, class diagram and diagram page

## Summary

The Enigma.Draw variants are complete. Three more shapes in the six palettes bring `Apps/draw/` to 36 SVGs
and its `preview.html` section to six rows, ready for the user's pick.

- **D Pencil:** a pencil drawing a connector out of a shape. It crosses the tile from the lower left to the
  upper right, with a light wood cone, deep lead, an accent body and a deep end. The connector runs from a
  main shape on the lower right to the pencil's tip.
- **E Class diagram:** two UML classes, each with a shade name compartment and two member compartments
  split by a rule. The child (lower left) inherits from the parent (upper right) through an elbow line. The
  line ends in a hollow head in the accent, pointing up at the parent.
- **F Diagram page:** an `.edraw` page with its folded corner (the shared `page()` helper). On it is a small
  flowchart in light: a step, the accent decision, and a second step, joined by connectors.

Like A–C, none of them paints in the tile's colour, so `export.py`'s `tile_free` takes any pick unchanged.

## Files/modules touched

- Modified: `Apps/generate.py`, `Apps/preview.html`
- Created: `Apps/draw/draw-{D,E,F}{1..6}.svg` (18 files)
- Created: `docs/done/FEATURE-6B94-PHASE02.md`; modified: `docs/roadmap.md`, `docs/plan/FEATURE-6B94.md`

## Deviations & follow-ups

- **Pencil composition.** The plan only said "drawing a connector out of a shape". The shape sits on the
  lower right and the pencil across the diagonal (see the decisions below).
- **Legibility at 16–32 px** (on the tile, and without it on light and dark, pixels ×4):
  - Pencil: the boldest of D–F. The pencil and the shape read at 16 px. The connector is 1.5 px at 32 px.
  - Class diagram: at 32 px the two classes, their headers and the accent head read. At 16 px the classes
    are two blocks and the head is an accent spot.
  - Diagram page: at 32 px the page, its fold and the accent decision read. At 16 px it is a page with an
    accent spot; the light steps merge.
- **The six side by side at 32 px:** each silhouette is distinct: a flowchart tree, overlapping shapes, a
  framed circle with handles, a diagonal pencil, two staggered classes, a folded page. Contact sheets are in
  the scratchpad (`final-all-overview.png`, `draw-r3.png`, `draw-def-r1.png`).
- **Palette contrast:** in Sky & Mint (3), the page's accent decision (mint) on the main page (sky) has low
  contrast. This comes from the palette, as FEATURE-DF20 noted for the WorkTracker checklist in Mint & Pink (5).
- **Next step (the user's):** pick a variant, then ask for the finals. That means a `CHOSEN` row in
  `export.py`, a grid-drawn small drawing for 16–32 px, and `final3/draw/` with the SVGs, the PNG frames and
  `enigma-draw.ico`.

## Build/test evidence

No build step or test suite; nothing to build or test. Baseline: see `docs/done/FEATURE-6B94-PHASE01.md`.
Checks by scratchpad scripts (not committed):

- **First run** (before any fix): every criterion passed. The visual review before it reworked two shapes.
  The class diagram's sideways head read as a "play" button. The pencil left the tile half empty. These were
  design changes, not fix cycles.
- **AC1:** 36 files `draw-{A..F}{1..6}.svg`. Each parses as XML, has view box `0 0 256 256` and the tile
  rect first, and carries the comment `DR-<L><N>: Enigma.Draw, <shape>, <palette>`.
- **AC2:** for D–F as for A–C: no tile colour past the tile rect, no forbidden element, only the palette's
  colours, and `export.tile_free(draw, p) == draw(p)`.
- **AC2 (size):** box of pixels with alpha ≥ 128 at 1024 px by `rsvg-convert`. The box is the same in all
  six palettes. Pencil 52..220 × 38.5..222 (longest 183.5), Class diagram 36..220 × 36..220 (184), Diagram
  page 62..194 × 44..212 (168). All lie within 32..224 and are 160–192 long. A–C unchanged from PHASE01.
- **AC3:** `preview.html` has the `draw` section with 6 rows and 36 cells, the Family column `DR-A1`…
  `DR-A6`, the `Draw` nav link, and the lead "306 variants for 11 applications". The six `·` are UTF-8,
  with no stray `B7`.
- **AC4:** the 270 other variants are byte-identical to the baseline regeneration. The 18 A–C files are
  byte-identical to PHASE01's. The changed paths stay within `Apps/generate.py`, `Apps/preview.html`,
  `Apps/draw/` and `docs/`.
- **AC5:** contact sheets of all six shapes, as above.

## Decisions taken at build time

| Question | Chosen | Why | Alternatives rejected |
|---|---|---|---|
| Pencil layout | Tip at the lower left, body up to the upper right across the tile; the shape on the lower right, the connector along the bottom into the tip | The usual writing angle; the pencil's length gives the drawing its weight | Shape top-left with an elbow connector and a short pencil (first pass: half the tile empty) |
| Pencil colours | Body accent, wood light, lead and end deep | The accent is the one highlight; light and deep read as wood and graphite in every palette | Body main (merges with the shape) |
| `pencil` helper | `pencil(tip, length, half, p)`, at 45°, proportions from its length | Keeps the drawing readable and the pick's small drawing easy to derive | Hard-coded points |
| Inheritance head | Hollow triangle (accent outline, 8 wide), pointing up at the parent's bottom | UML's generalization; pointing up reads as "parent above". Sideways it read as a play button | Filled head (that is not UML inheritance); pointing right |
| Class compartments | Shade name compartment, one deep member bar in each of two compartments, a shade rule between | The UML classifier's three compartments with the fewest marks that still read at 32 px | Two or three bars per compartment (noise at 32 px) |
| `uml_class` helper | `uml_class(x, y, w, h, p)` | Drawn twice | Inline |
| Diagram on the page | Light step, accent decision, light step, light connectors | Echoes shape A, so the page reads as "a diagram file"; light reads on main in every palette | Main nodes (invisible on the main page) |
| Documentation sweep | No edit: no README, CHANGELOG, CLAUDE.md or AGENTS.md | — | — |
