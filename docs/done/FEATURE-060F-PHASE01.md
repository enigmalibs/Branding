# FEATURE-060F-PHASE01 — Desktop: shell, dark/light, docking

## Summary

Enigma.Avalonia.Desktop joins the icon variants. `generate.py` has an `avalonia-desktop` entry (prefix `AD`)
with its first three shapes in the six palettes: 18 SVGs in `Apps/avalonia-desktop/`, plus its section,
navigation link and Family column in `preview.html`.

- **A Shell** (the Family shape): the navigation shell. A title bar, a navigation pane with the selected item
  in the accent, and a page.
- **B Dark and light:** the theme's two variants on one monitor, a sun in the accent over the light half and a
  moon over the dark one.
- **C Docking:** the five zones a pane can drop on (`DockPosition`): a tabbed pane in the centre and an edge on
  each side, one of them in the accent.

None of them paints in the tile's colour, so `export.py`'s `tile_free` takes any of them unchanged.

## Files/modules touched

- Modified: `Apps/generate.py`, `Apps/preview.html`
- Created: `Apps/avalonia-desktop/avalonia-desktop-{A,B,C}{1..6}.svg` (18 files)
- Created: `docs/done/FEATURE-060F-PHASE01.md`; modified: `docs/roadmap.md`, `docs/plan/FEATURE-060F.md`

## Deviations & follow-ups

- **B has a sun and a moon**, not the plan's accent disc across the diagonal: the plain disc did not say
  "dark and light".
- **Legibility at 16–32 px** (on the tile, and without it on light and dark):
  - Shell: at 32 px the three panels, the selected item and the page's card read. At 16 px the pane's other
    items merge.
  - Dark and light: at 32 px the sun and the moon read. At 16 px the monitor, the diagonal and the sun hold,
    and the moon blurs.
  - Docking: the five zones and the accent edge read at every size; the tabs blur at 16 px.

## Build/test evidence

No build step or test suite; nothing to build or test. Checks by scratchpad scripts (not committed):

- **Run baseline** (at `6dcf205`, the starting `HEAD`, in a scratch copy): `generate.py` regenerated the 450
  variant SVGs and `preview.html` byte-identically. No pre-existing failure or warning to carry.
- **First run:** every criterion passed; no fix cycle.
- **Criteria 1, 2:** the 18 files parse, with the view box, tile rect and comment as planned; no tile colour
  past the tile rect, only the allowed elements and each palette's colours;
  `export.tile_free(draw, p) == draw(p)` for all 18.
- **Criterion 3** (`export.visible_bounds`, the same box in all six palettes): Shell 36..220 × 46..210
  (longest 184), Dark and light 34..222 × 42..214 (188), Docking 36..220 × 36..220 (184).
- **Criterion 4:** the section has 3 rows and 18 cells; the `Avalonia.Desktop` link, `AD-A1`…`AD-A6` in the
  Family rows and "468 variants for 16 applications" are there; the six `·` are UTF-8.
- **Criterion 5:** the 643 other files under `Apps/` are byte-identical to the baseline; changed paths stay
  within the allowed ones.
- **Criterion 6:** contact sheets in the scratchpad: the six palettes, and Soft at 32, 24 and 16 px on the
  tile and without it on light and dark.

## Decisions taken at build time

| Question | Chosen | Why | Alternatives rejected |
|---|---|---|---|
| How Shell differs from Enigma.TextEditor's window | Three panels apart from each other, a light card on the page | TextEditor's final is one solid window with a gutter | One solid window |
| Docking's drawing | A cross: the centre pane and four bars | Matches the library's zones, and holds at 16 px | Mitred bands round a square (reads as a picture frame); a layout of tabbed panes (reads as folders) |
| Where `light` may go | Only inside a drawing | On the outline it vanishes on a light desktop | Light parts on the outline |
| Documentation sweep | No edit: the repository has no README, CHANGELOG, CLAUDE.md or AGENTS.md | — | — |
