# FEATURE-060F-PHASE04 — Mobile: colour ring, roller, companion

## Summary

The Enigma.Avalonia.Mobile variants are complete, and with them both libraries'. Three more shapes in the six
palettes bring `Apps/avalonia-mobile/` to 36 SVGs and its `preview.html` section to six rows, ready for the
user's picks:

- **D Colour ring:** a phone inside a ring of the palette's colours, one segment in the accent.
- **E Roller:** a paint roller passing over a phone, leaving it in the accent: re-colouring an application.
- **F Companion:** a phone in front of a desktop window, the same accent on both: one palette, two libraries.

Like A–C, none of them paints in the tile's colour, so `export.py`'s `tile_free` takes any pick unchanged.

## Files/modules touched

- Modified: `Apps/generate.py`, `Apps/preview.html`
- Created: `Apps/avalonia-mobile/avalonia-mobile-{D,E,F}{1..6}.svg` (18 files)
- Created: `docs/done/FEATURE-060F-PHASE04.md`; modified: `docs/roadmap.md`, `docs/plan/FEATURE-060F.md`

## Deviations & follow-ups

- None from the plan.
- **Legibility at 16–32 px** (on the tile, and without it on light and dark):
  - Colour ring: at 32 px the six segments and the phone read. At 16 px the ring's gaps blur; ring, accent and
    phone hold.
  - Roller: at 32 px the painted top, the roller and its handle read. At 16 px the two colours hold and the
    handle thins; on its own it can pass for a jar.
  - Companion: at 32 px the window, the phone and both accents read. At 16 px the phone merges into the window
    on a light desktop: its small drawing would need a wider gap.
- **The six side by side at 32 px:** each silhouette is distinct. Swatches and Colour ring are the clearest.
- **Next step (the user's):** pick a variant for each library, then ask for the finals: a `CHOSEN` row in
  `export.py` each, a grid-drawn small drawing for 16–32 px where the master blurs, and
  `final3/avalonia-desktop/` and `final3/avalonia-mobile/` with the SVGs, the PNG frames and the `.ico`.

## Build/test evidence

No build step or test suite; nothing to build or test. Baseline: see `docs/done/FEATURE-060F-PHASE01.md`.
Checks by scratchpad scripts (not committed):

- **First run:** every criterion passed; no fix cycle.
- **Criteria 1, 2:** 36 files `avalonia-mobile-{A..F}{1..6}.svg`; the 18 new ones parse, with the view box, tile
  rect and comment as planned, only the allowed elements and each palette's colours, and
  `export.tile_free(draw, p) == draw(p)`.
- **Criterion 3**, the same box in all six palettes: Colour ring 34..222 × 34..222 (longest 188), Roller
  44..213 × 34..222 (188), Companion 32..224 × 46..218 (192).
- **Criterion 4:** the section has 6 rows and 36 cells; the lead reads "522 variants for 17 applications"; every
  image the page names exists. The two new sections, the navigation and the Family rows were also looked at in
  headless Firefox.
- **Criterion 5:** the 643 other files under `Apps/` are byte-identical to the baseline, and the earlier phases'
  54 files to PHASE03's commit; changed paths stay within the allowed ones.
- **Criterion 6:** contact sheets of the six mobile shapes in the scratchpad, as in PHASE01.

## Decisions taken at build time

| Question | Chosen | Why | Alternatives rejected |
|---|---|---|---|
| The ring's colours | Accent, then main, shade and deep in mirror order | All show on a light desktop, and the ring stays balanced | A light segment (vanishes on a light desktop) |
| The roller's colour | Shade | Stands apart from the painted top and from the rest of the phone | Light (vanishes on a light desktop) |
| Documentation sweep | No edit: the repository has no README, CHANGELOG, CLAUDE.md or AGENTS.md | — | — |
