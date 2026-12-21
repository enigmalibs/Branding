# FEATURE-6B94 — Draw app icon variants

**Status:** IN PROGRESS
**Type:** FEATURE
**Branch:** feature/feature-6b94-phase01-flowchart-shapes-selection, feature/feature-6b94-phase02-pencil-class-page
**Run:** feature/2026-12-21-draw-icon-variants

## Objective

Add Enigma.Draw to the application icon variants: six shapes in the six palettes — 36 SVGs in `Apps/draw/`,
written by `Apps/generate.py` — and its section in `Apps/preview.html`, so the user can pick one. One of the
shapes is a flowchart (the draft's one requirement). Exporting the pick (master and small SVG, PNG frames,
`.ico` in `final3/`) is the user's next request, once the pick is made.

## Context & constraints

- Enigma.Draw (sibling repository `../Enigma.Draw`, read only here) is a cross-platform Avalonia diagram
  editor in the spirit of draw.io. It has a zoomable canvas with a grid, and geometric shapes: rectangle,
  ellipse, diamond, terminator, document, cylinder, note… It has connectors (arrows, dashed lines, UML ends),
  UML class diagrams (classifiers with name, attribute and operation compartments), and selection with
  resize and rotate handles. Diagrams are saved as `.edraw` files and exported as SVG or PNG. The application
  has no icon yet.
- `generate.py` draws every variant: `APPS` lists each application's shapes, each a function `draw(p)` of
  a `Palette` (roles main, shade, deep, accent, light) returning SVG elements in a 256-unit view box;
  `svg()` puts them on the tile (`#1E1F22`, 8..248, rounded 48). `write_preview()` builds `preview.html`:
  navigation, the Family rows (shape A of every application, or its `family` letter), one section per
  application with each shape at 64 to 16 px and in the six palettes, and the pick bar.
- `export.py` makes the finals in `final3/` from a `CHOSEN` row: the variant without the tile —
  `tile_free` asks the drawing for `cut=True` when it paints in the tile's colour — scaled to fill 16..240,
  plus a grid-drawn small drawing for the 16–32 px frames.
- The sibling drawings span about 150–188 units, inside 32..224, using `path`, `rect`, `circle`, `ellipse`
  and `g transform` only: no masks, clip paths, gradients, filters, text or images.
- Baseline at `274cf58`: in a scratch copy, `generate.py` regenerates the 270 variant SVGs and
  `preview.html` byte-identically.
- No build step or test suite. Linux, Python 3.14, LF line endings; `rsvg-convert` (what `export.py` uses)
  and Pillow are installed.

## Design

- `APPS` gains a last entry: key `draw`, prefix `DR`, name `Enigma.Draw`, with six shapes:

  | Letter | Shape         | Drawing                                                                                       |
  |--------|---------------|-----------------------------------------------------------------------------------------------|
  | A      | Flowchart     | A start terminator, an arrow down to a decision diamond in the accent, branching to two steps. |
  | B      | Shapes        | The shape palette's basics overlapping: a rounded square, a circle and a triangle in the accent. |
  | C      | Selection     | A shape in its selection frame: eight resize handles and the rotate handle in the accent.      |
  | D      | Pencil        | A pencil, its body in the accent, drawing a connector out of a shape.                          |
  | E      | Class diagram | Two UML classes in compartments, joined by an inheritance arrow, its hollow head in the accent. |
  | F      | Diagram page  | An `.edraw` page with its folded corner, carrying nodes joined by connectors, one in the accent. |

- Shape A is the Family shape (no `family` key needed): the flowchart is the concept the user asked for.
- Export-ready: no drawing paints in the tile's colour — a hole is an even-odd cut-out — so `tile_free`
  returns it unchanged and the pick needs no `cut=True` mode. Colours only from palette roles. No text.
- Original drawings: no imitation of draw.io's, diagrams.net's or any other product's mark.
- The siblings' SVG subset; computed coordinates through `n()`; helpers (`stroke`, `tick`,
  `rounded_rect_d`, `page`…) reused where they fit.

## Phases

### PHASE01 — Flowchart, shapes and selection

**Status:** DONE

Steps:
1. `generate.py`: a `# --- Enigma.Draw` section with the drawings of shapes A–C; the `draw` entry last in
   `APPS`.
2. Run `python3 generate.py`; review the 18 SVGs in a scratchpad contact sheet — 128, 64, 32, 24 and 16 px,
   on the tile, and without it on light and dark backgrounds — and adjust.
3. Verify with scratchpad scripts; write `docs/done/FEATURE-6B94-PHASE01.md`.

Acceptance criteria:
1. `Apps/draw/draw-{A,B,C}{1..6}.svg`: 18 files, well-formed XML, `viewBox="0 0 256 256"`, the tile rect
   first, the comment `DR-<L><N>: Enigma.Draw, <shape>, <palette>`.
2. Export-ready: no `#1E1F22` beyond the tile rect; no `mask`, `clipPath`, gradient, `filter`, `pattern`,
   `use`, `text` or `image`; each file's colours are its palette's (plus the tile's);
   `export.tile_free(draw, p) == draw(p)`.
3. Size: rendered without the tile at 1024 px by `rsvg-convert`, each drawing's box of pixels with
   alpha ≥ 128 lies within 32..224 on both axes, its longest side 160–192 units.
4. `preview.html`: the Enigma.Draw section (3 rows × 6 cells), its `Draw` navigation link, `DR-A<N>` in the
   six Family rows, the lead counting 288 variants for 11 applications; the `·` still UTF-8.
5. Regression: in a scratch copy the 270 existing variant SVGs regenerate byte-identically; the run's diff
   against `main` touches only `Apps/generate.py`, `Apps/preview.html`, `Apps/draw/` and `docs/`.
6. Legibility: every shape's silhouette reads at 32 px on the tile (contact sheet); the flowchart reads as a
   flowchart (terminator, decision, steps, arrows); notes per shape at 16–32 px in the done doc.

### PHASE02 — Pencil, class diagram and diagram page

**Status:** TODO

Steps:
1. `generate.py`: the drawings of shapes D–F, added to the `draw` entry.
2. Regenerate; review the 18 new SVGs in the contact sheet; adjust.
3. Verify; a contact sheet of all six shapes in the scratchpad; write `docs/done/FEATURE-6B94-PHASE02.md`.

Acceptance criteria:
1. `Apps/draw/` holds the 36 files `draw-{A..F}{1..6}.svg`, as PHASE01 criterion 1.
2. Criteria 2 and 3 of PHASE01 for shapes D–F.
3. `preview.html`: six rows in the Enigma.Draw section; the lead counts 306 variants for 11 applications.
4. Regression as PHASE01 criterion 5; shapes A–C byte-identical to PHASE01's.
5. Legibility as PHASE01 criterion 6; the six shapes tell apart at 32 px.

## Out of scope

- Exporting the finals — the `CHOSEN` row, the small drawing, PNG frames and `.ico` in `final3/draw/` —
  until the user picks.
- Adding the icon to the Enigma.Draw repository (its csproj `ApplicationIcon`, window icon, installer).
- Changing the other applications' variants, the palettes, the tile, `export.py`, `final3/` or the layout of
  `preview.html`.

## Decisions taken autonomously

| Question | Chosen | Why | Alternatives rejected |
|---|---|---|---|
| Which concepts? | Flowchart, Shapes, Selection, Pencil, Class diagram, Diagram page | Each draws something Enigma.Draw does: flowchart shapes and connectors, the shape palette, selection with resize/rotate handles, drawing, UML class diagrams, `.edraw` files. Six is the most shapes any sibling has: the widest pick | A vector pen nib with Bézier anchors (vector illustration, not diagrams); a magnifier for zoom (too close to `FE-C` Search); a network of identical nodes (generic, and close to draw.io's mark) |
| Where the flowchart goes | Shape A, the Family shape | The draft's one requirement, so it represents Draw in the Family rows; the user can still pick any other | Last letter; a `family` key pointing elsewhere |
| Palettes | All six | Every application's variants come in the six; the finals so far use Soft (2), but the pick is the user's | Soft only |
| Where the variants come from | A new `APPS` entry in `generate.py`, appended last | Same pipeline and preview page the user picked from before; navigation, Family rows and counts follow | A separate script or page for one application |
| Key and prefix | `draw`, `DR` | The siblings' kebab-case keys and initials (`backup` / `BK`, `launchpad` / `LP`) | `enigma-draw`; `DW`, `DRW` |
| Tile | On the tile like every variant, without tile-coloured paint; holes are even-odd cut-outs | A uniform preview, and the later export takes any pick through `tile_free` as is | Tile-coloured knockouts plus a `cut=True` mode (more code at export) |
| Text or letters | None | Language-neutral, and letters blur at 16 px | A `D` monogram; labels in the flowchart's boxes |
| Look-alikes | Original drawings; no product mark imitated | A brand of its own, and no confusion with draw.io / diagrams.net, which the app is inspired by | Echoing draw.io's three-boxes logo |
| Finals now? | No: variants and preview only | The draft: the user picks a favourite, then the finals are generated in `final3/` | Exporting all six, or a guessed pick |
| Small drawings now? | No: at export, for the pick | FEATURE-BF15 and the WorkTracker export draw one for the chosen variant only | Six small drawings, five discarded |
| Size | Box within 32..224, longest side 160–192 units | The siblings' range on the same tile; filling the frame is the export's job | Filling 16..240 now |
| Renderer for the checks | `rsvg-convert` and Pillow from scratchpad scripts | Installed; `rsvg-convert` is what `export.py` renders the finals with; installs nothing | Installing a browser or resvg |
| Phasing | Two phases of three shapes, the flowchart in the first | Each a reviewable commit, verifiable alone; the required shape lands first | One dev with 36 SVGs; six one-shape phases |
