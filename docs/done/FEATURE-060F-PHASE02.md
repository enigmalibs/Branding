# FEATURE-060F-PHASE02 — Desktop: ribbon, dialog, controls

## Summary

The Enigma.Avalonia.Desktop variants are complete. Three more shapes in the six palettes bring
`Apps/avalonia-desktop/` to 36 SVGs and its `preview.html` section to six rows:

- **D Ribbon:** the selected tab opening into its panel, the large button in the accent beside four small ones.
- **E Dialog:** a content dialog over the window that opened it, its default button in the accent.
- **F Controls:** a switch turned on in the accent, a slider and a drop-down.

Like A–C, none of them paints in the tile's colour, so `export.py`'s `tile_free` takes any pick unchanged.

## Files/modules touched

- Modified: `Apps/generate.py`, `Apps/preview.html`
- Created: `Apps/avalonia-desktop/avalonia-desktop-{D,E,F}{1..6}.svg` (18 files)
- Created: `docs/done/FEATURE-060F-PHASE02.md`; modified: `docs/roadmap.md`, `docs/plan/FEATURE-060F.md`

## Deviations & follow-ups

- None from the plan.
- **Legibility at 16–32 px** (on the tile, and without it on light and dark):
  - Ribbon: at 32 px the tab, the large button and the four small ones read. At 16 px the small buttons merge
    into one light patch; the outline holds, and can pass for a folder.
  - Dialog: at 32 px the title and both buttons read. At 16 px the dialog and its accent button hold; the text
    blurs.
  - Controls: at 32 px the three rows read. At 16 px it is the weakest of the six: three bars and an accent
    blob. Its small drawing would need two rows, or the switch alone.
- **The six side by side at 32 px:** each silhouette is distinct. Dark and light and Docking are the clearest
  at 16 px.

## Build/test evidence

No build step or test suite; nothing to build or test. Baseline: see `docs/done/FEATURE-060F-PHASE01.md`.
Checks by scratchpad scripts (not committed):

- **First run:** every criterion passed; no fix cycle.
- **Criteria 1, 2:** 36 files `avalonia-desktop-{A..F}{1..6}.svg`; the 18 new ones parse, with the view box,
  tile rect and comment as planned, only the allowed elements and each palette's colours, and
  `export.tile_free(draw, p) == draw(p)`.
- **Criterion 3**, the same box in all six palettes: Ribbon 34..224 × 58..200 (longest 190), Dialog
  34..222 × 40..216 (188), Controls 36..220 × 38..218 (184).
- **Criterion 4:** the section has 6 rows and 36 cells; the lead reads "486 variants for 16 applications".
- **Criterion 5:** the 643 other files under `Apps/` are byte-identical to the baseline, and the 18 A–C files to
  PHASE01's commit; changed paths stay within the allowed ones.
- **Criterion 6:** a contact sheet of all six shapes in the scratchpad, as in PHASE01.

## Decisions taken at build time

| Question | Chosen | Why | Alternatives rejected |
|---|---|---|---|
| Where the window behind the dialog shows | Above and below only, the dialog being wider | The dialog stays large, and no gap has to be cut round it | A dialog centred inside a full window (small, and another window like Shell) |
| Which controls | Switch, slider, drop-down | Three silhouettes that differ, as on a settings page | Text editors (three identical boxes); a check box (Enigma.Tasks) |
| Documentation sweep | No edit: the repository has no README, CHANGELOG, CLAUDE.md or AGENTS.md | — | — |
