# FEATURE-60D4 — Core library icon variants

**Status:** IN PROGRESS
**Type:** FEATURE
**Branch:** feature/feature-60d4-phase01-padlock-keypair-block, feature/feature-60d4-phase02-fingerprint-lattice-otp
**Run:** feature/2026-12-29-core-icon-variants

## Objective

Add Enigma.Core to the icon variants: six shapes in the six palettes — 36 SVGs in `Apps/core/`, written by
`Apps/generate.py` — and its section in `Apps/preview.html`, so the user can pick one. The shapes come from
what the repository does, not from its name (the draft's one requirement). Exporting the pick to `final3/` is
the user's next request.

## Context & constraints

- Enigma.Core (sibling repository `../Enigma.Core`, read only here) is a .NET cryptography library, published
  on NuGet and built on BouncyCastle. It has block ciphers (AES and eleven others, in ECB/CBC/CTR/GCM), stream
  ciphers, RSA encryption and signatures, post-quantum ML-KEM and ML-DSA ("both built on module lattices"),
  X.509 certificates, hashing, HMAC, HOTP/TOTP one-time passwords, key derivation, encoding and CRC checksums,
  all behind services and factories. It is a library: it has no window or screen to draw. It has no icon yet.
- `generate.py` draws every variant: `APPS` lists each application's shapes, each a function `draw(p)` of a
  `Palette` (roles main, shade, deep, accent, light) returning SVG elements in a 256-unit view box; `svg()`
  puts them on the tile (`#1E1F22`). `write_preview()` builds `preview.html` from the same list.
- `export.py` makes the finals from a `CHOSEN` row: the variant without the tile (`tile_free`), scaled to fill
  16..240, plus a grid-drawn small drawing for the 16–32 px frames.
- Siblings already hold some of the vocabulary of security: a certificate, a single key, a seal (Licensing);
  a vault, a shield, a small lock on a folder (Backup); a key on a page (HardCopy); a cube (Msi).
- Baseline at `da39aab`: in a scratch copy, `generate.py` regenerates the 342 variant SVGs and `preview.html`
  byte-identically.
- No build step or test suite. Linux, Python 3.14, LF line endings; `rsvg-convert` and Pillow are installed.

## Design

- `APPS` gains a last entry: key `core`, prefix `CO`, name `Enigma.Core`, with six shapes:

  | Letter | Shape         | What it stands for           | Drawing                                                                  |
  |--------|---------------|------------------------------|--------------------------------------------------------------------------|
  | A      | Padlock       | Encryption, the whole library | A closed padlock, its keyhole on an accent disc.                         |
  | B      | Key pair      | RSA: public and private keys | Two crossed keys, one in the accent.                                     |
  | C      | Cipher block  | Block ciphers                | AES's state: 4 × 4 bytes, the diagonal that ShiftRows gathers in the accent. |
  | D      | Fingerprint   | Hashing, thumbprints         | A fingerprint's ridges, one of them in the accent.                       |
  | E      | Lattice       | ML-KEM and ML-DSA            | A skewed lattice of points, a short vector between two in the accent.    |
  | F      | One-time code | HOTP and TOTP                | A code's masked digits inside a countdown ring, the time left in the accent. |

- Shape A is the Family shape: it stands for the whole library, the others for one category each.
- Nothing from the name: no Enigma machine or rotor, no maze, no nucleus, atom or processor core.
- Export-ready: no drawing paints in the tile's colour — a hole is an even-odd cut-out — so `tile_free`
  returns it unchanged. Colours only from palette roles. No text.
- Original drawings: no imitation of BouncyCastle's or any other product's mark.
- The siblings' SVG subset (`path`, `rect`, `circle`, `ellipse`, `g transform`); computed coordinates through
  `n()`; helpers (`stroke`, `rounded_rect_d`, `circle_d`…) reused where they fit.

## Phases

### PHASE01 — Padlock, key pair and cipher block

**Status:** DONE

Steps:
1. `generate.py`: a `# --- Enigma.Core` section with the drawings of shapes A–C; the `core` entry last in
   `APPS`.
2. Run `python3 generate.py`; review the 18 SVGs in a scratchpad contact sheet — 128, 64, 32, 24 and 16 px,
   on the tile, and without it on light and dark backgrounds — and adjust.
3. Verify with scratchpad scripts; write `docs/done/FEATURE-60D4-PHASE01.md`.

Acceptance criteria:
1. `Apps/core/core-{A,B,C}{1..6}.svg`: 18 files, well-formed XML, `viewBox="0 0 256 256"`, the tile rect
   first, the comment `CO-<L><N>: Enigma.Core, <shape>, <palette>`.
2. Export-ready: no `#1E1F22` beyond the tile rect; no `mask`, `clipPath`, gradient, `filter`, `pattern`,
   `use`, `text` or `image`; each file's colours are its palette's (plus the tile's);
   `export.tile_free(draw, p) == draw(p)`.
3. Size: rendered without the tile at 1024 px by `rsvg-convert`, each drawing's box of pixels with
   alpha ≥ 128 lies within 32..224 on both axes, its longest side 160–192 units.
4. `preview.html`: the Enigma.Core section (3 rows × 6 cells), its `Core` navigation link, `CO-A<N>` in the
   six Family rows, the lead counting 360 variants for 13 applications; the `·` still UTF-8.
5. Regression: the 342 existing variant SVGs stay byte-identical; the run's diff against `main` touches only
   `Apps/generate.py`, `Apps/preview.html`, `Apps/core/` and `docs/`.
6. Legibility: every shape's silhouette reads at 32 px, on the tile and without it on light and dark; notes
   per shape at 16–32 px in the done doc.

### PHASE02 — Fingerprint, lattice and one-time code

**Status:** TODO

Steps:
1. `generate.py`: the drawings of shapes D–F, added to the `core` entry.
2. Regenerate; review the 18 new SVGs in the contact sheet; adjust.
3. Verify; a contact sheet of all six shapes in the scratchpad; write `docs/done/FEATURE-60D4-PHASE02.md`.

Acceptance criteria:
1. `Apps/core/` holds the 36 files `core-{A..F}{1..6}.svg`, as PHASE01 criterion 1.
2. Criteria 2 and 3 of PHASE01 for shapes D–F.
3. `preview.html`: six rows in the Enigma.Core section; the lead counts 378 variants for 13 applications.
4. Regression as PHASE01 criterion 5; shapes A–C byte-identical to PHASE01's.
5. Legibility as PHASE01 criterion 6; the six shapes tell apart at 32 px.

## Out of scope

- Exporting the finals — the `CHOSEN` row, the small drawing, PNG frames and `.ico` in `final3/core/` —
  until the user picks.
- Adding the icon to the Enigma.Core repository (its csproj `PackageIcon`, README).
- Changing the other applications' variants, the palettes, the tile, `export.py`, `final3/` or the layout of
  `preview.html`.

## Decisions taken autonomously

| Question | Chosen | Why | Alternatives rejected |
|---|---|---|---|
| Which concepts? | Padlock, Key pair, Cipher block, Fingerprint, Lattice, One-time code | One per main capability in the README: encryption, RSA, block ciphers, hashing, post-quantum, one-time passwords. Six is the most shapes any sibling has: the widest pick | A rotor, a maze, a nucleus or a chip (from the name, which the draft rules out); a shield, a certificate, a single key, a vault, a cube (siblings' shapes); a factory or plug for services and DI (says nothing of cryptography) |
| The Family shape | A, Padlock | It stands for the library as a whole; the others for one category | Cipher block (needs to know AES to be read) |
| Palettes | All six | Every application's variants come in the six; the pick is the user's | Soft only, the one every final uses |
| Where the variants come from | A new `APPS` entry in `generate.py`, appended last | Same pipeline and preview page as before; navigation, Family rows and counts follow | A separate script or page |
| Key and prefix | `core`, `CO` | The siblings' kebab-case keys and two-letter prefixes | `enigma-core`; `CR` (reads as "code review") |
| A library among applications | Same page and same treatment | The user asked for it the same way, and `final3/` is where they want the result | A separate `Libraries` folder or section |
| Tile and holes | On the tile, no tile-coloured paint; holes are even-odd cut-outs | The later export takes any pick through `tile_free` as is | Tile-coloured knockouts plus a `cut=True` mode |
| Text or digits | None | Language-neutral, and glyphs blur at 16 px | Digits in the one-time code; hex in the cipher block |
| Finals or small drawings now? | No | The draft: the user picks first | Exporting a guessed pick |
| Size | Box within 32..224, longest side 160–192 units | The siblings' range on the same tile | Filling 16..240 now |
| Phasing | Two phases of three shapes | Each a reviewable commit, verifiable alone | One dev with 36 SVGs; six one-shape phases |
