# FEATURE-60D4-PHASE02 — Fingerprint, lattice and one-time code

## Summary

The Enigma.Core variants are complete. Three more shapes in the six palettes bring `Apps/core/` to 36 SVGs
and its `preview.html` section to six rows, ready for the user's pick:

- **D Fingerprint:** hashing, since a digest is data's fingerprint (and a certificate's thumbprint is one).
  Broken ridges round one centre, the loop in the accent.
- **E Lattice:** ML-KEM and ML-DSA, both built on lattices. Nine points of a skewed lattice, and a short
  vector in the accent from the middle one to a neighbour that no line joins to it.
- **F One-time code:** HOTP and TOTP. Six masked digits inside a countdown ring, the time left in the accent.

Like A–C, none of them paints in the tile's colour, so `export.py`'s `tile_free` takes any pick unchanged.

## Files/modules touched

- Modified: `Apps/generate.py`, `Apps/preview.html`
- Created: `Apps/core/core-{D,E,F}{1..6}.svg` (18 files)
- Created: `docs/done/FEATURE-60D4-PHASE02.md`; modified: `docs/roadmap.md`, `docs/plan/FEATURE-60D4.md`

## Deviations & follow-ups

- None from the plan.
- **Legibility at 16–32 px** (on the tile, and without it on light and dark):
  - Fingerprint: at 32 px the ridges and the accent loop read. At 16 px the ridges merge into a blurred oval
    round the accent loop: its small drawing would need fewer ridges.
  - Lattice: at 32 px the points, lines and arrow read. At 16 px it is the weakest of the six; its small
    drawing would need fewer points.
  - One-time code: at 32 px the ring and the six digits read. At 16 px the ring holds and the digits blur.
- **The six side by side at 32 px:** each silhouette is distinct. Padlock is the clearest at every size.
- **Next step (the user's):** pick a variant, then ask for the finals: a `CHOSEN` row in `export.py`, a
  grid-drawn small drawing for 16–32 px, and `final3/core/` with the SVGs, the PNG frames and
  `enigma-core.ico`.

## Build/test evidence

No build step or test suite; nothing to build or test. Baseline: see `docs/done/FEATURE-60D4-PHASE01.md`.
Checks by scratchpad scripts (not committed):

- **First check run:** every criterion passed; no fix cycle. The visual review before it reworked two shapes:
  the lattice's arrow hid the point it leads to and the drawing was too wide, and the code's digits were small.
- **AC1:** 36 files `core-{A..F}{1..6}.svg`, each parsing, with the view box, tile rect and comment as planned.
- **AC2:** for D–F, no tile colour past the tile rect, only the allowed elements and each palette's colours,
  and `export.tile_free(draw, p) == draw(p)`. Boxes, the same in all six palettes: Fingerprint
  42.5..213.5 × 36.5..219.5 (longest 183), Lattice 34..222 × 48..208 (188), One-time code 38..218 × 38..218
  (180).
- **AC3:** the `core` section has 6 rows and 36 cells; the lead reads "378 variants for 13 applications"; the
  six `·` are UTF-8.
- **AC4:** the 496 other files under `Apps/` are byte-identical to the baseline, and the 18 A–C files to
  PHASE01's commit; changed paths stay within the four allowed.
- **AC5:** contact sheets of D–F and of all six shapes in the scratchpad, as above.

## Decisions taken at build time

| Question | Chosen | Why | Alternatives rejected |
|---|---|---|---|
| Fingerprint's accent | The loop, the second ridge from the middle | Long enough to read at 16 px | The core line (thin); the outer ridge (reads as a frame) |
| Lattice size | Three points by three, joined by lines | The fewest that still show a lattice rather than a cell | Four by four or a hexagonal patch (mush at 32 px); points without lines (reads as a dot grid) |
| The vector's end | The arrow touches the goal's rim, the goal stays main | Shows that it leads to a lattice point | The arrow over the goal (first pass: the point disappeared) |
| Digits | Six dots in two rows of three | A one-time code has six digits by default; two rows leave them large | One row of six (tiny); three dots (reads as a "more" menu); real digits |
| Countdown direction | Time runs out clockwise from the top | A clock's direction | Anticlockwise |
| Documentation sweep | No edit: the repository has no README, CHANGELOG, CLAUDE.md or AGENTS.md | — | — |
