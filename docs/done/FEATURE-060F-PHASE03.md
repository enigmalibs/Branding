# FEATURE-060F-PHASE03 — Mobile: screen, dark/light, swatches

## Summary

Enigma.Avalonia.Mobile joins the icon variants. `generate.py` has an `avalonia-mobile` entry (prefix `AM`)
with its first three shapes in the six palettes: 18 SVGs in `Apps/avalonia-mobile/`, plus its section,
navigation link and Family column in `preview.html`.

- **A Screen** (the Family shape), the pair of AD-A: the same panels on a phone, the navigation pane become a
  bottom bar with its selected item in the accent.
- **B Dark and light**, the pair of AD-B: the same split screen, sun and moon, on a phone.
- **C Swatches:** the palette as a fan of four colour chips on one rivet, the front one in the accent.

None of them paints in the tile's colour, so `export.py`'s `tile_free` takes any of them unchanged.

## Files/modules touched

- Modified: `Apps/generate.py`, `Apps/preview.html`, `Apps/avalonia-desktop/avalonia-desktop-B{1..6}.svg`
- Created: `Apps/avalonia-mobile/avalonia-mobile-{A,B,C}{1..6}.svg` (18 files)
- Created: `docs/done/FEATURE-060F-PHASE03.md`; modified: `docs/roadmap.md`, `docs/plan/FEATURE-060F.md`

## Deviations & follow-ups

- **Criterion 5 is not met to the letter: PHASE01's six AD-B files changed.** The review of AM-B showed a pale
  fringe round the dark half of the screen, where the light half lay under it. `dark_light_screen`, which both
  shapes share, now draws the two halves apart. The drawing is otherwise the same, and its box did not move.
  Every other earlier variant is byte-identical.
- **Legibility at 16–32 px** (on the tile, and without it on light and dark):
  - Screen: at 32 px the three panels and the bottom bar's accent item read. At 16 px the phone and its card
    hold; the accent shrinks to a spot.
  - Dark and light: at 32 px the sun and the moon read. At 16 px the phone, the diagonal and the sun hold.
  - Swatches: the clearest of the three, down to 16 px. It says "palette", not "phone".
- Phones are narrow: Screen and Dark and light paint less of the frame than the other shapes, at the same
  height.

## Build/test evidence

No build step or test suite; nothing to build or test. Baseline: see `docs/done/FEATURE-060F-PHASE01.md`.
Checks by scratchpad scripts (not committed):

- **First run:** every criterion passed. The visual review then led to the change above; run again, everything
  passed but the check on earlier phases' files, which lists the six AD-B files and no other.
- **Criteria 1, 2:** the 18 files parse, with the view box, tile rect and comment as planned, only the allowed
  elements and each palette's colours, and `export.tile_free(draw, p) == draw(p)`. The same holds for the
  redrawn AD-B.
- **Criterion 3**, the same box in all six palettes: Screen and Dark and light 74..182 × 34..222 (longest 188),
  Swatches 38..222 × 36..220 (184).
- **Criterion 4:** the section has 3 rows and 18 cells; the `Avalonia.Mobile` link, `AM-A1`…`AM-A6` in the
  Family rows and "504 variants for 17 applications" are there.
- **Criterion 5:** the 643 files of the baseline under `Apps/` are byte-identical; changed paths stay within
  the allowed ones; AD-B as above.
- **Criterion 6:** a contact sheet next to AD-A and AD-B in the scratchpad: the pairs read as pairs.

## Decisions taken at build time

| Question | Chosen | Why | Alternatives rejected |
|---|---|---|---|
| The fringe on AD-B | Fix it in the shared helper, here | The pair must match, and nothing has been picked yet | Fixing AM-B only; leaving it |
| Where the pairing is stated | In the Mobile section's text | PHASE01 would have named shapes that did not exist yet | In both sections |
| The chips' colours | Accent, main, shade, deep | All four show on a light desktop | A light chip |
| Documentation sweep | No edit: the repository has no README, CHANGELOG, CLAUDE.md or AGENTS.md | — | — |
