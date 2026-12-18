# FEATURE-DF20 — WorkTracker app icon variants

**Status:** IN PROGRESS
**Type:** FEATURE
**Branch:** feature/feature-df20-phase01-checklist-board-timeline, feature/feature-df20-phase02-calendar-progress-stack
**Run:** feature/2026-12-18-worktracker-icon-variants

## Objective

Add Enigma.WorkTracker to the application icon variants: six shapes in the six palettes — 36 SVGs in
`Apps/work-tracker/`, written by `Apps/generate.py` — and its section in `Apps/preview.html`, so the user
can pick one. Exporting the pick (master and small SVG, PNG frames, `.ico` in `final3/`) is the user's next
request, once the pick is made.

## Context & constraints

- Enigma.WorkTracker (sibling repository, read only here) tracks work by project and topic. A topic holds
  tasks — a status from `Idea` to `Done`, a priority, a due date, tags — and a timeline of follow-ups
  (calls, meetings, decisions, notes). A Dashboard lists what needs attention: overdue, due soon, blocked,
  waiting. An AI assistant reads and changes the data. The application has no icon yet.
- `generate.py` draws every variant: `APPS` lists each application's shapes, each a function `draw(p)` of
  a `Palette` (roles main, shade, deep, accent, light) returning SVG elements in a 256-unit view box;
  `svg()` puts them on the tile (`#1E1F22`, 8..248, rounded 48). `write_preview()` builds `preview.html`:
  navigation, the Family rows (shape A of every application, or its `family` letter), one section per
  application with each shape at 64 to 16 px and in the six palettes, and the pick bar.
- `export.py` makes the finals in `final3/` from a `CHOSEN` row: the variant without the tile —
  `tile_free` asks the drawing for `cut=True` when it paints in the tile's colour — scaled to fill 16..240,
  plus a grid-drawn small drawing for the 16–32 px frames.
- The sibling drawings span about 140–188 units, inside 34..222, using `path`, `rect`, `circle`, `ellipse`
  and `g transform` only: no masks, clip paths, gradients, filters, text or images.
- Baseline at `b8bdf9e`: in a scratch copy, `generate.py` regenerates the 234 variant SVGs and
  `preview.html` identically.
- No build step or test suite. `rsvg-convert`, resvg and Pillow are not installed; Microsoft Edge is.
- Working tree CRLF through `core.autocrlf=true`; Python 3.15 on Windows.

## Design

- `APPS` gains a last entry: key `work-tracker`, prefix `WT`, name `Enigma.WorkTracker`, with six shapes:

  | Letter | Shape     | Drawing                                                                                  |
  |--------|-----------|------------------------------------------------------------------------------------------|
  | A      | Checklist | A clipboard: a light sheet of three task rows, two ticked in the accent, one still open. |
  | B      | Board     | A Kanban board: three columns of cards, one card in the accent moving across.            |
  | C      | Timeline  | A follow-up timeline: a rail with entries on alternate sides, the latest in the accent.  |
  | D      | Calendar  | A calendar page on its rings, a grid of days, the due day in the accent with a tick.     |
  | E      | Progress  | A ring three quarters done in main on a shade track, an accent tick at its centre.       |
  | F      | Stack     | Project, topic and task as three stacked cards, the front one carrying an accent tick.   |

- Export-ready: no drawing paints in the tile's colour — a hole is an even-odd cut-out — so `tile_free`
  returns it unchanged and the pick needs no `cut=True` mode. Colours only from palette roles. No text.
- The siblings' SVG subset; computed coordinates through `n()`.
- `write_icons` and `write_preview` write with `encoding="utf-8"`.

## Phases

### PHASE01 — Checklist, board and timeline shapes

**Status:** DONE

Steps:
1. `generate.py`: a `# --- Enigma.WorkTracker` section with the drawings of shapes A–C; the `work-tracker`
   entry in `APPS`; `encoding="utf-8"` on both `write_text` calls.
2. Run `python generate.py`; review the 18 SVGs in a scratchpad contact sheet — 256, 64, 32, 24 and 16 px,
   on the tile and without it on light and dark backgrounds — and adjust.
3. Verify with scratchpad scripts; write `docs/done/FEATURE-DF20-PHASE01.md`.

Acceptance criteria:
1. `Apps/work-tracker/work-tracker-{A,B,C}{1..6}.svg`: 18 files, well-formed XML, `viewBox="0 0 256 256"`,
   the tile rect first, the comment `WT-<L><N>: Enigma.WorkTracker, <shape>, <palette>`.
2. Export-ready: no `#1E1F22` beyond the tile rect; no `mask`, `clipPath`, gradient, `filter`, `text` or
   `image`; each file's colours are its palette's (plus the tile's).
3. Size: rendered without the tile at 1024 px, each drawing's box of pixels with alpha ≥ 128 lies within
   32..224 on both axes, its longest side 160–192 units.
4. `preview.html`: the Enigma.WorkTracker section (3 rows × 6 cells), its navigation link, `WT-A<N>` in the
   six Family rows, the lead counting 252 variants for 10 applications; the `·` still UTF-8.
5. Regression: in a scratch copy the 234 existing variant SVGs regenerate byte-identically; the run's diff
   against `main` touches only `Apps/generate.py`, `Apps/preview.html`, `Apps/work-tracker/` and `docs/`.
6. Legibility: every shape's silhouette reads at 32 px on the tile (contact sheet); notes per shape at
   16–32 px in the done doc.

### PHASE02 — Calendar, progress and stack shapes

**Status:** TODO

Steps:
1. `generate.py`: the drawings of shapes D–F, added to the `work-tracker` entry.
2. Regenerate; review the 18 new SVGs in the contact sheet; adjust.
3. Verify; a contact sheet of all six shapes in the scratchpad; write `docs/done/FEATURE-DF20-PHASE02.md`.

Acceptance criteria:
1. `Apps/work-tracker/` holds the 36 files `work-tracker-{A..F}{1..6}.svg`, as PHASE01 criterion 1.
2. Criteria 2 and 3 of PHASE01 for shapes D–F.
3. `preview.html`: six rows in the Enigma.WorkTracker section; the lead counts 270 variants.
4. Regression as PHASE01 criterion 5; shapes A–C byte-identical to PHASE01's.
5. Legibility as PHASE01 criterion 6; the six shapes tell apart at 32 px.

## Out of scope

- Exporting the finals — the `CHOSEN` row, the small drawing, PNG frames and `.ico` — until the user picks.
- Adding the icon to the Enigma.WorkTracker repository.
- Changing the other applications' variants, the palettes, the tile, `export.py`, `final3/` or the layout of
  `preview.html`.

## Decisions taken autonomously

| Question | Chosen | Why | Alternatives rejected |
|---|---|---|---|
| Which concepts? | Checklist, Board, Timeline, Calendar, Progress, Stack | Each draws something the WorkTracker README names: tasks, statuses, follow-ups, due dates, the Dashboard, projects › topics › tasks. Six is the most shapes any sibling has: the widest pick | Stopwatch or clock (the app tracks tasks and follow-ups, not hours); an AI sparkle (the assistant is a side feature); three or four shapes |
| Palettes | All six | Every application's variants come in the six; the finals so far use Soft (2), but the pick is the user's | Soft only |
| Where the variants come from | A new `APPS` entry in `generate.py`, appended last | Same pipeline and same preview page the user picked from before; navigation, Family rows and counts follow | A separate script or page for one application |
| Key and prefix | `work-tracker`, `WT` | The siblings' kebab-case and initials (`file-explorer` / `FE`) | `worktracker`, `WKT` |
| Tile | On the tile like every variant, without tile-coloured paint; holes are even-odd cut-outs | A uniform preview, and the later export takes any pick through `tile_free` as is | Tile-coloured knockouts plus a `cut=True` mode (more code at export) |
| Text or letters | None | Language-neutral, and letters blur at 16 px | A `WT` monogram |
| Finals now? | No: variants and preview only | The draft: the user picks, then asks for ico, SVGs and PNGs | Exporting all six, or a guessed pick |
| Small drawings now? | No: at export, for the pick | FEATURE-BF15 draws one for the chosen variant only | Six small drawings, five discarded |
| Size | Box within 32..224, longest side 160–192 units | The siblings' range on the same tile; filling the frame is the export's job | Filling 16..240 now |
| `preview.html` encoding | `encoding="utf-8"` on `generate.py`'s writes | This run regenerates `preview.html`; its `·` must stay UTF-8 whatever the Python version (a follow-up of FEATURE-8F6B and BF15) | Relying on Python 3.15's UTF-8 default |
| Renderer for the checks | Headless Edge from scratchpad scripts | Installed; used for `final3/`; installs nothing | Installing rsvg-convert, resvg or Pillow |
| Phasing | Two phases of three shapes | Each a reviewable commit, verifiable alone | One dev with 36 SVGs; six one-shape phases |
