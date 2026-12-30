# FEATURE-060F — Avalonia libraries icon variants

**Status:** IN PROGRESS
**Type:** FEATURE
**Branch:** feature/feature-060f-phase01-shell-variants-docking, feature/feature-060f-phase02-ribbon-dialog-controls, feature/feature-060f-phase03-screen-variants-swatches, feature/feature-060f-phase04-ring-roller-companion
**Run:** feature/2026-12-30-avalonia-icon-variants

## Objective

Add the two libraries of the Enigma.Avalonia repository, Enigma.Avalonia.Desktop and Enigma.Avalonia.Mobile,
to the icon variants: six shapes each in the six palettes — 72 SVGs in `Apps/avalonia-desktop/` and
`Apps/avalonia-mobile/`, written by `Apps/generate.py` — and their sections in `Apps/preview.html`, so the
user can pick. Exporting the picks to `final3/` is the user's next request.

## Context & constraints

- Sibling repository `../Enigma.Avalonia`, read only here. Two NuGet packages released at the same version:
  - **Enigma.Avalonia.Desktop**, a control library for Avalonia 12 desktop applications: a navigation shell, a
    ribbon, a docking host (drop zones: the centre and the four edges, `DockPosition`), fourteen typed
    editors, a content dialog over an overlay, an info bar, settings cards, collection views, and one theme in
    Dark and Light.
  - **Enigma.Avalonia.Mobile**, a theme and nothing else: the desktop library's palette (31 colours in Dark
    and Light, 28 brushes that follow the variant) for Android and iOS applications. It ships no controls and
    is compiled from the desktop library's own files.
- Neither has an icon yet.
- `generate.py` draws every variant: `APPS` lists each application's shapes, each a function `draw(p)` of a
  `Palette` returning SVG elements in a 256-unit view box; `svg()` puts them on the tile. `write_preview()`
  builds `preview.html` from the same list. `export.py` later makes the finals from a `CHOSEN` row.
- Siblings already use a window (Enigma.TextEditor's final, WorkTracker's board, FileExplorer's dual pane), a
  grid of tiles (Launchpad, Core's final) and a pencil (Draw).
- Baseline at `6dcf205`: in a scratch copy, `generate.py` regenerates the 450 variant SVGs and `preview.html`
  byte-identically.
- No build step or test suite. `rsvg-convert` and Pillow are installed.

## Design

`APPS` gains two last entries.

**Key `avalonia-desktop`, prefix `AD`, name `Enigma.Avalonia.Desktop`:**

| Letter | Shape          | What it stands for            | Drawing                                                                      |
|--------|----------------|-------------------------------|------------------------------------------------------------------------------|
| A      | Shell          | NavigationView, the whole app | A window and its navigation pane, the selected page in the accent.           |
| B      | Dark and light | The theme's two variants      | A monitor, its screen split between dark and light, an accent disc across.   |
| C      | Docking        | DockingHost                   | A pane's five drop zones, the centre and four edges, one edge in the accent. |
| D      | Ribbon         | Ribbon                        | A ribbon under its selected tab, its large button in the accent.             |
| E      | Dialog         | ContentDialog, Overlay        | A dialog over a window, its default button in the accent.                    |
| F      | Controls       | Editors, settings cards       | A switch, a slider and a drop-down, the switch on in the accent.             |

**Key `avalonia-mobile`, prefix `AM`, name `Enigma.Avalonia.Mobile`:**

| Letter | Shape          | What it stands for               | Drawing                                                                    |
|--------|----------------|----------------------------------|----------------------------------------------------------------------------|
| A      | Screen         | An application in this theme     | A phone and its bottom bar, the selected tab in the accent. Pairs with AD-A. |
| B      | Dark and light | Following the device's dark mode | A phone, its screen split as AD-B's monitor.                               |
| C      | Swatches       | The palette                      | A fan of colour chips, the front one in the accent.                        |
| D      | Colour ring    | The palette, on a phone          | A phone inside a ring of the palette's colours.                            |
| E      | Roller         | Re-colouring an application      | A paint roller covering a phone's screen in the accent.                    |
| F      | Companion      | One palette, two packages        | A phone in front of a desktop window, both with the same accent.           |

- Shape A is each library's Family shape. A and B are matched pairs, so the two icons can be picked as one set.
- Export-ready: no drawing paints in the tile's colour — a hole or gap is a cut-out — so `tile_free` returns
  it unchanged. Colours only from palette roles. No text.
- Original drawings: nothing from Avalonia's, Android's or Apple's marks, no recognisable phone model.
- The siblings' SVG subset (`path`, `rect`, `circle`, `ellipse`, `g transform`); existing helpers where they fit.

## Phases

Criteria common to the phases, for the shapes each one adds:

1. 18 files `Apps/<key>/<key>-<L>{1..6}.svg`: well-formed XML, `viewBox="0 0 256 256"`, the tile rect first,
   the comment `<PREFIX>-<L><N>: <name>, <shape>, <palette>`.
2. Export-ready: no `#1E1F22` beyond the tile rect; no `mask`, `clipPath`, gradient, `filter`, `pattern`,
   `use`, `text` or `image`; each file's colours are its palette's; `export.tile_free(draw, p) == draw(p)`.
3. Size: rendered without the tile, each drawing's box (`export.visible_bounds`) lies within 32..224 on both
   axes, its longest side 160–192 units.
4. `preview.html`: the section has one row of six cells per shape, its navigation link, its Family column, and
   the lead counts the variants and applications (below); the `·` still UTF-8.
5. Regression: every variant SVG that existed before the phase stays byte-identical; the run's diff against
   `main` touches only `Apps/generate.py`, `Apps/preview.html`, the two new folders and `docs/`.
6. Legibility: each silhouette reads at 32 px, on the tile and without it on light and dark; notes per shape at
   16–32 px in the done doc.

### PHASE01 — Desktop: shell, dark/light, docking

**Status:** DONE

Steps:
1. `generate.py`: an `# --- Enigma.Avalonia.Desktop` section with shapes A–C; the `avalonia-desktop` entry.
2. Regenerate; review a scratchpad contact sheet (128 to 16 px, on the tile, without it on light and dark).
3. Verify with scratchpad scripts; write the done doc.

Acceptance: the common criteria; the lead counts 468 variants for 16 applications.

### PHASE02 — Desktop: ribbon, dialog, controls

**Status:** DONE

Steps: shapes D–F, regenerate, review, verify, done doc.

Acceptance: the common criteria; 486 variants for 16 applications; the six desktop shapes tell apart at 32 px.

### PHASE03 — Mobile: screen, dark/light, swatches

**Status:** DONE

Steps: an `# --- Enigma.Avalonia.Mobile` section with shapes A–C and the `avalonia-mobile` entry; regenerate,
review next to AD-A and AD-B, verify, done doc.

Acceptance: the common criteria; 504 variants for 17 applications; AM-A and AM-B read as pairs of AD-A and AD-B.

### PHASE04 — Mobile: colour ring, roller, companion

**Status:** TODO

Steps: shapes D–F, regenerate, review, verify, done doc; a contact sheet of all twelve shapes.

Acceptance: the common criteria; 522 variants for 17 applications; the six mobile shapes tell apart at 32 px.

## Out of scope

- Exporting the finals — `CHOSEN` rows, small drawings, PNG frames and `.ico` in `final3/` — until the user picks.
- Adding icons to the Enigma.Avalonia repository (csproj `PackageIcon`, READMEs, the showcase's `app.ico`).
- Changing the other variants, the palettes, the tile, `export.py`, `final3/` or the layout of `preview.html`.

## Decisions taken autonomously

| Question | Chosen | Why | Alternatives rejected |
|---|---|---|---|
| One icon or two? | Two sets, one per library | The draft names both libraries, and they do different things: controls, and a theme | One shared icon, as Enigma.Icons's three libraries have (the user can still pick one for both) |
| How do the two relate? | Shapes A and B are matched pairs, C–F each library's own | A matched set stays available without limiting the choice | Six pairs (Mobile has no docking, ribbon or dialog); no pairs |
| Desktop's concepts | Shell, Dark and light, Docking, Ribbon, Dialog, Controls | The README's main features, each with its own silhouette | Collection view (reads as a table editor); info bar (a plain strip); file pickers (FileExplorer's folder) |
| Mobile's concepts | Screen, Dark and light, Swatches, Colour ring, Roller, Companion | All it ships is a palette for phones; four of the six show a phone, all six show colour or theme | Mobile controls (it ships none); an Android or Apple shape (trademarks) |
| The Family shape | A for both | It stands for the whole library, and the two are a pair | Docking (needs explaining) |
| Avalonia's mark | Not used | A third party's trademark | A variation on it |
| Keys and prefixes | `avalonia-desktop` `AD`, `avalonia-mobile` `AM` | The siblings' kebab-case keys and two-letter prefixes | `avalonia/` with both inside (`generate.py` maps one key to one folder) |
| Palettes, tile and page | The six palettes, the same tile, the same page | Same pipeline as every sibling | Dark and Light tiles; a separate page |
| Finals now? | No | The draft: the user picks first | Exporting guessed picks |
| Work items and phasing | One item, four phases of three shapes | Same request, same repository; each phase a reviewable commit | Two items; one dev with 72 SVGs |
