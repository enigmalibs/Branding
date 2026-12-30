#!/usr/bin/env python3
"""
Exports the icons chosen from preview.html into final3/<app>/, without the tile and filling the frame:

    enigma-<app>.svg            the master: the chosen variant, for the 40 px frames and up
    enigma-<app>-small.svg      a simpler drawing for the 16 to 32 px frames, where the master blurs;
                                an application without one uses its master for every frame
    png/enigma-<app>-<N>.png    every size in SIZES, each rendered by rsvg-convert from its drawing
    enigma-<app>.ico            the same PNGs, unchanged and smallest first, as 32-bit PNG entries

    python3 export.py           writes final3/, the only target; python3 export.py final3 does the same

A drawing that painted in the tile's colour to show the tile through -- the GitClient ring, the rocket's
window, the QR finder holes, the gap round the licence seal -- has those parts cut out, so the desktop
shows through instead.

Every drawing spans the live area LIVE -- 16 to 240 of the 256-unit view box -- on its longest side,
centred. The master is the chosen variant without the tile, in one transform, scaled and centred from its
bounds as rsvg-convert renders them. The small drawing is not scaled, which would move its edges off whole
pixels: it is drawn on the live area, its straight edges on the 16-unit grid -- whole pixels at 16 and
32 px.

The variants themselves stay in <app>/ and are not touched.
"""
import struct
import subprocess
import sys
import tempfile
import zlib
from pathlib import Path

sys.dont_write_bytecode = True
import generate as g  # noqa: E402
from generate import TILE, stroke  # noqa: E402

ROOT = Path(__file__).resolve().parent
# The output folder, under ROOT.
TARGET = "final3"
REGENERATE = f"Regenerate the SVGs, the PNG frames and the .ico with: python3 Branding/Apps/export.py {TARGET}"
SIZES = (16, 20, 24, 32, 40, 48, 64, 96, 128, 256)
SMALL_UP_TO = 32
# The square, in view-box units, whose side the longest side of a filling drawing spans: 1 px of margin
# at 16 px, a 16-unit grid step. The masters follow it; the *_small_live drawings are laid out on it by hand,
# on the grid, and must be redrawn if it changes.
LIVE = (16, 240)
# The resolution at which a drawing is rendered to measure its bounds: 1/4 unit per pixel.
MEASURE_PX = 1024


def ink(p):
    """The marks drawn on main at small sizes: deep, darkened until it still reads at 16 px."""
    r, gr, b = (int(p.deep[i:i + 2], 16) for i in (1, 3, 5))
    return "#{:02X}{:02X}{:02X}".format(*(round(c * 0.65) for c in (r, gr, b)))


# --- the small drawings: heavier marks, fewer details, the longest side spanning LIVE, centred, with every
# horizontal and vertical edge on the 16-unit grid -- whole pixels at 16 and 32 px. Drawn without the tile:
# what showed the tile through is a cut-out from the start. -----------------------------------------------

def git_client_small_live(p):
    # 32-unit lines and main nodes of radius 32, so it still paints a quarter of its frame. The branch node
    # is the smaller one; that leaves the drawing 2 units left of centre, the price of keeping both lines on
    # the grid.
    return [
        stroke("M80 48V208", p.main, 32),
        stroke("M80 208H136A40 40 0 0 0 176 168V128", p.accent, 32),
        *(f'<circle cx="80" cy="{y}" r="32" fill="{p.main}"/>' for y in (48, 128, 208)),
        f'<circle cx="176" cy="128" r="28" fill="{p.accent}"/>',
    ]


def markdown_editor_small_live(p):
    # The frame's outer corners are rounded by 16: near the master's.
    frame = g.rounded_rect_d(16, 64, 224, 128, 16) + g.rounded_rect_d(32, 80, 192, 96, 8)
    return [
        f'<path d="{frame}" fill="{p.main}" fill-rule="evenodd"/>',
        f'<path d="M48 160V96H80L96 116L112 96H144V160H112V132L96 152L80 132V160Z" fill="{p.main}"/>',
        f'<path d="M176 96H192V128H208L184 160L160 128H176Z" fill="{p.accent}"/>',
    ]


def text_editor_small_live(p):
    return [
        f'<rect x="16" y="32" width="224" height="192" rx="24" fill="{p.main}"/>',
        f'<path d="M40 32H48V176H16V56A24 24 0 0 1 40 32Z" fill="{p.shade}"/>',
        f'<path d="M16 176H240V200A24 24 0 0 1 216 224H40A24 24 0 0 1 16 200Z" fill="{ink(p)}"/>',
        f'<rect x="32" y="192" width="48" height="16" rx="4" fill="{p.accent}"/>',
        f'<rect x="64" y="64" width="128" height="16" fill="{ink(p)}"/>',
        f'<rect x="64" y="96" width="80" height="16" fill="{ink(p)}"/>',
        f'<rect x="64" y="128" width="112" height="16" fill="{ink(p)}"/>',
        f'<rect x="160" y="80" width="16" height="48" fill="{p.accent}"/>',
    ]


def hardcopy_small_live(p):
    # The three finder patterns and the accent block, without the data modules. A finder pattern spans
    # 6 grid units: a ring of 1, a hole of 1, a centre of 2.
    out = []
    for x, y in ((16, 16), (144, 16), (16, 144)):
        ring = g.rounded_rect_d(x, y, 96, 96, 16) + g.rounded_rect_d(x + 16, y + 16, 64, 64, 6)
        out += [f'<path d="{ring}" fill="{p.main}" fill-rule="evenodd"/>',
                f'<rect x="{x + 32}" y="{y + 32}" width="32" height="32" fill="{p.main}"/>']
    return out + [f'<rect x="160" y="160" width="64" height="64" rx="12" fill="{p.accent}"/>']


def backup_small_live(p):
    # Five teeth, and a keyhole 2 units wide: centred on the zip, 1 unit would straddle two pixels.
    teeth = [f'<rect x="{96 if i % 2 == 0 else 128}" y="{32 + i * 16}" width="32" height="16" fill="{ink(p)}"/>'
             for i in range(5)]
    return [
        f'<path d="M48 16H160L224 80V224A16 16 0 0 1 208 240H48A16 16 0 0 1 32 224V32A16 16 0 0 1 48 16Z" fill="{p.main}"/>',
        f'<path d="M160 16V80H224Z" fill="{p.shade}"/>',
        *teeth,
        f'<rect x="96" y="128" width="64" height="80" rx="16" fill="{p.accent}"/>',
        f'<rect x="112" y="160" width="32" height="32" rx="4" fill="{p.main}"/>',
    ]


def licensing_small_live(p):
    # The seal's gap ring, out to 50, is cut out of the certificate and the tails, as in the master.
    # The tails end at 224, so the drawing is centred between the certificate's top and their tips.
    seal, gap = (176, 160), 50
    tails = [g.ribbon_tail(*seal, deg, 63, 14) for deg in (-20, 20)]
    return [
        f'<path d="{g.subtract_circle(g.rounded_rect_outline(16, 32, 224, 144, 16), seal, gap)}" fill="{p.main}"/>',
        f'<rect x="48" y="64" width="112" height="16" fill="{ink(p)}"/>',
        f'<rect x="48" y="96" width="80" height="16" fill="{ink(p)}"/>',
        *(f'<path d="{g.subtract_circle(g.polygon_outline(t), seal, gap)}" fill="{p.accent}"/>' for t in tails),
        f'<circle cx="{seal[0]}" cy="{seal[1]}" r="34" fill="{p.accent}"/>',
    ]


def work_tracker_small_live(p):
    # The three follow-ups, 5 x 4 grid steps each and without their lines, on a rail 2 steps wide: a rail of
    # one step could not be centred on the grid. Each pointer overlaps its bubble by 2 units and turns the same
    # way round as it, so the two fill as one; the pointers are the only diagonals.
    out = [f'<rect x="112" y="16" width="32" height="224" fill="{p.shade}"/>']
    for y, left, fill in ((16, False, p.accent), (96, True, p.main), (176, False, p.main)):
        mid = y + 32
        bubble = g.rounded_rect_d(16 if left else 160, y, 80, 64, 16)
        pointer = (f"M94 {mid - 12}L108 {mid}L94 {mid + 12}Z" if left else
                   f"M162 {mid + 12}L148 {mid}L162 {mid - 12}Z")
        out.append(f'<path d="{bubble}{pointer}" fill="{fill}"/>')
    return out


def draw_small_live(p):
    # The start, the decision and its two steps, with the branches' arrowheads but not the start's. Each step is
    # 5 grid steps wide, so its centre lies on a half step and a branch one step wide can stand on it; the stub
    # under the start is 2 steps wide, as one could not be centred. The diamond and the arrowheads are the only
    # diagonals.
    return [
        f'<rect x="64" y="16" width="128" height="48" rx="24" fill="{p.main}"/>',
        f'<rect x="112" y="64" width="32" height="32" fill="{p.shade}"/>',
        f'<path d="M48 128H96V144H64V160H48Z" fill="{p.shade}"/>',
        f'<path d="M208 128H160V144H192V160H208Z" fill="{p.shade}"/>',
        g.poly([(32, 160), (80, 160), (56, 192)], p.shade),
        g.poly([(176, 160), (224, 160), (200, 192)], p.shade),
        g.poly([(128, 80), (184, 136), (128, 192), (72, 136)], p.accent),
        f'<rect x="16" y="192" width="80" height="48" rx="12" fill="{p.main}"/>',
        f'<rect x="160" y="192" width="80" height="48" rx="12" fill="{p.main}"/>',
    ]


def tasks_small_live(p):
    # The three items: boxes of 4 grid steps, 1 step apart, and bars of 2. The ticks, cut out heavier than the
    # master's, are the only diagonals.
    out = []
    for i, (y, w) in enumerate(((16, 144), (96, 112), (176, 128))):
        box = g.rounded_rect_d(16, y, 64, 64, 12)
        hole = g.tick_d(42, y + 48, 20, 16) if i < 2 else g.rounded_rect_d(32, y + 16, 32, 32, 4)
        out += [f'<path d="{box}{hole}" fill="{p.accent if i < 2 else p.main}" fill-rule="evenodd"/>',
                f'<rect x="96" y="{y + 16}" width="{w}" height="32" rx="8" fill="{p.main}"/>']
    return out


def core_small_live(p):
    # Three bytes by three, not four by four: with cells of 4 grid steps, 1 step apart, they span LIVE on the
    # grid, which no four cells can. The diagonal still runs from corner to corner.
    return [f'<rect x="{16 + col * 80}" y="{16 + row * 80}" width="64" height="64" rx="14" '
            f'fill="{p.accent if row == col else p.main if col > row else p.shade}"/>'
            for row in range(3) for col in range(3)]


def icons_small_live(p):
    # The four glyphs, 6 grid steps each and 2 apart. The heart's notch is deeper than the master's, to show at
    # 16 px, and the top edge of the star's arms lies next to the grid line at 176.
    house = g.rounded_poly_d([(64, 16), (112, 64), (112, 112), (16, 112), (16, 64)], [6, 6, 8, 8, 6])
    return [
        f'<path d="{house}M48 112V80H80V112Z" fill="{p.main}" fill-rule="evenodd"/>',
        f'<path d="M192 112L144 64V36A20 20 0 0 1 182 28L192 48L202 28A20 20 0 0 1 240 36V64Z" fill="{p.accent}"/>',
        f'<path d="{g.star_d(64, 193, 53, 3)}" fill="{p.shade}"/>',
        f'<path d="M184 144.7A48 48 0 1 0 239.3 200A42 42 0 0 1 184 144.7Z" fill="{p.main}"/>',
    ]


def data_encryption_small_live(p):
    # The page's top, 8 grid steps high, and two rows of bytes instead of three: 2 steps each, 1 apart. Four of
    # them make the page 11 steps wide, so the drawing lies half a step left of centre, the price of keeping it
    # on the grid. The fold is the only diagonal.
    return [
        f'<path d="M44 16H160L208 64V144H32V28A12 12 0 0 1 44 16Z" fill="{p.main}"/>',
        f'<path d="M160 16V64H208Z" fill="{p.shade}"/>',
        f'<rect x="64" y="64" width="64" height="16" fill="{ink(p)}"/>',
        f'<rect x="64" y="96" width="112" height="16" fill="{ink(p)}"/>',
        *(f'<rect x="{32 + col * 48}" y="{y}" width="32" height="32" rx="5" fill="{p.accent}"/>'
          for y, cols in ((160, (0, 1, 2, 3)), (208, (0, 2))) for col in cols),
    ]


def avalonia_desktop_small_live(p):
    # The three panels, 1 grid step apart: a title bar without its buttons, the navigation pane with two items
    # under the selected one instead of three, and the page. The only curves are the corners.
    return [
        f'<path d="M32 32H224A16 16 0 0 1 240 48V64H16V48A16 16 0 0 1 32 32Z" fill="{p.shade}"/>',
        f'<path d="M16 80H96V224H32A16 16 0 0 1 16 208Z" fill="{p.main}"/>',
        f'<rect x="32" y="96" width="48" height="32" rx="6" fill="{p.accent}"/>',
        *(f'<rect x="32" y="{y}" width="48" height="16" fill="{ink(p)}"/>' for y in (144, 176)),
        f'<path d="M112 80H240V208A16 16 0 0 1 224 224H112Z" fill="{p.main}"/>',
        f'<rect x="128" y="96" width="96" height="48" rx="6" fill="{p.light}"/>',
        f'<rect x="128" y="160" width="96" height="16" fill="{ink(p)}"/>',
        f'<rect x="128" y="192" width="64" height="16" fill="{ink(p)}"/>',
    ]


def avalonia_mobile_small_live(p):
    # The three panels, 1 grid step apart like the desktop library's: the page keeps its card but not its lines,
    # which leaves the bottom bar 4 steps, for a selected item 2 steps square.
    top = "M64 64V40A24 24 0 0 1 88 16H168A24 24 0 0 1 192 40V64Z" + g.rounded_rect_d(112, 32, 32, 16, 4)
    return [
        f'<path d="{top}" fill="{p.shade}" fill-rule="evenodd"/>',
        f'<rect x="64" y="80" width="128" height="80" fill="{p.main}"/>',
        f'<rect x="80" y="96" width="96" height="48" rx="6" fill="{p.light}"/>',
        f'<path d="M64 176H192V216A24 24 0 0 1 168 240H88A24 24 0 0 1 64 216Z" fill="{p.main}"/>',
        f'<rect x="80" y="192" width="32" height="32" rx="6" fill="{p.accent}"/>',
        *(f'<rect x="{x}" y="192" width="16" height="32" fill="{ink(p)}"/>' for x in (128, 160)),
    ]


# Application key, chosen variant (shape letter, palette number), file stem, and small drawing or None.
CHOSEN = [
    ("git-client", "A", 2, "enigma-git-client", git_client_small_live),
    ("msi", "A", 2, "enigma-msi", None),
    ("launchpad", "A", 2, "enigma-launchpad", None),
    ("markdown-editor", "A", 2, "enigma-markdown-editor", markdown_editor_small_live),
    ("text-editor", "B", 2, "enigma-text-editor", text_editor_small_live),
    ("file-explorer", "E", 2, "enigma-file-explorer", None),
    ("hardcopy", "B", 2, "enigma-hardcopy", hardcopy_small_live),
    ("backup", "B", 2, "enigma-backup", backup_small_live),
    ("licensing", "A", 2, "enigma-licensing", licensing_small_live),
    ("work-tracker", "C", 2, "enigma-work-tracker", work_tracker_small_live),
    ("draw", "A", 2, "enigma-draw", draw_small_live),
    ("tasks", "A", 2, "enigma-tasks", tasks_small_live),
    ("core", "C", 2, "enigma-core", core_small_live),
    ("icons", "A", 2, "enigma-icons", icons_small_live),
    ("data-encryption", "D", 2, "enigma-data-encryption", data_encryption_small_live),
    ("avalonia-desktop", "A", 2, "enigma-avalonia-desktop", avalonia_desktop_small_live),
    ("avalonia-mobile", "A", 2, "enigma-avalonia-mobile", avalonia_mobile_small_live),
]


def document(comment, size, body):
    inner = "\n".join("  " + line for line in body)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            f"<!--\n{comment}\n-->\n"
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 256 256">\n'
            f"{inner}\n</svg>\n")


def tile_free(draw, p):
    """draw(p) without the tile: a drawing that paints in the tile's colour is drawn with cut=True, which
    cuts those parts out instead."""
    body = draw(p)
    if any(TILE in line for line in body):
        body = draw(p, cut=True)
        if any(TILE in line for line in body):
            raise ValueError(f"{draw.__name__}(cut=True) still paints in the tile's colour")
    return body


def decimals(v):
    return f"{v:.4f}".rstrip("0").rstrip(".")


def png_alpha(data):
    """The alpha channel of an 8-bit RGBA, non-interlaced PNG -- what rsvg-convert writes -- one bytes
    object per row."""
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file")
    pos, idat, w, h = 8, b"", 0, 0
    while pos < len(data):
        length, kind = struct.unpack(">I4s", data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + length]
        if kind == b"IHDR":
            w, h, depth, colour, _, _, interlace = struct.unpack(">IIBBBBB", body)
            if (depth, colour, interlace) != (8, 6, 0):
                raise ValueError(f"not an 8-bit RGBA, non-interlaced PNG: depth {depth}, colour type {colour}, "
                                 f"interlace {interlace}")
        elif kind == b"IDAT":
            idat += body
        pos += 12 + length
    raw, stride = zlib.decompress(idat), w * 4
    prev, rows = bytearray(stride), []
    for y in range(h):
        start = y * (stride + 1)
        kind, line = raw[start], bytearray(raw[start + 1:start + 1 + stride])
        if kind == 1:
            for i in range(4, stride):
                line[i] = (line[i] + line[i - 4]) & 255
        elif kind == 2:
            line = bytearray((a + b) & 255 for a, b in zip(line, prev))
        elif kind == 3:
            for i in range(stride):
                line[i] = (line[i] + ((line[i - 4] if i >= 4 else 0) + prev[i]) // 2) & 255
        elif kind == 4:
            for i in range(stride):
                a, b, c = (line[i - 4], prev[i], prev[i - 4]) if i >= 4 else (0, prev[i], 0)
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                line[i] = (line[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        elif kind:
            raise ValueError(f"unknown PNG filter {kind}")
        rows.append(bytes(line[3::4]))
        prev = line
    return rows


HALF_COVERED = bytes(int(a >= 128) for a in range(256))


def visible_bounds(body):
    """The box (x0, y0, x1, y1), in view-box units, of what the drawing paints: rendered by rsvg-convert at
    MEASURE_PX, the pixels at least half covered."""
    with tempfile.TemporaryDirectory() as tmp:
        src, png = Path(tmp) / "drawing.svg", Path(tmp) / "drawing.png"
        src.write_text(document("  Measured by export.py.", 256, body), encoding="utf-8")
        subprocess.run(["rsvg-convert", "-w", str(MEASURE_PX), "-h", str(MEASURE_PX), str(src), "-o", str(png)],
                       check=True)
        alpha = png_alpha(png.read_bytes())
    marks = [row.translate(HALF_COVERED) for row in alpha]
    rows = [y for y, m in enumerate(marks) if 1 in m]
    if not rows:
        raise ValueError("the drawing paints nothing")
    x0 = min(m.find(1) for m in marks if 1 in m)
    x1 = max(m.rfind(1) for m in marks if 1 in m) + 1
    unit = 256 / MEASURE_PX
    return x0 * unit, rows[0] * unit, x1 * unit, (rows[-1] + 1) * unit


def fill_live(body):
    """body in one transform that scales it until its longest side spans LIVE and centres it there, and
    the scale."""
    x0, y0, x1, y1 = visible_bounds(body)
    low, high = LIVE
    scale = (high - low) / max(x1 - x0, y1 - y0)
    middle = (low + high) / 2
    move = (middle - scale * (x0 + x1) / 2, middle - scale * (y0 + y1) / 2)
    return [f'<g transform="translate({decimals(move[0])} {decimals(move[1])}) scale({decimals(scale)})">',
            *("  " + line for line in body), "</g>"], scale


def write_ico(path, frames):
    """frames: (size, PNG bytes) pairs, smallest first. A 256 px entry stores its size as 0."""
    offset = 6 + 16 * len(frames)
    entries, data = b"", b""
    for size, png in frames:
        entries += struct.pack("<BBBBHHII", size % 256, size % 256, 0, 0, 1, 32, len(png), offset + len(data))
        data += png
    path.write_bytes(struct.pack("<HHH", 0, 1, len(frames)) + entries + data)


def export(key, letter, number, stem, small):
    app = next(a for a in g.APPS if a["key"] == key)
    title, draw = next((t, d) for s, t, _, d in app["shapes"] if s == letter)
    p = next(p for p in g.PALETTES if p.number == number)
    variant = f'{app["prefix"]}-{letter}{number}'
    folder = ROOT / TARGET / key
    (folder / "png").mkdir(parents=True, exist_ok=True)

    icon = f"application icon without the tile, filling the frame ({TARGET})"
    body, scale = fill_live(tile_free(draw, p))
    master = folder / f"{stem}.svg"
    frames_note = (f"The master for the {SIZES[SIZES.index(SMALL_UP_TO) + 1]} px frames and up; the "
                   f"{SIZES[0]} to {SMALL_UP_TO} px frames come from {stem}-small.svg, simplified for their size."
                   if small else f"The master for every frame, {SIZES[0]} to {SIZES[-1]} px.")
    master.write_text(document(
        f"  {app['name']} {icon}: {variant} in Branding/Apps/preview.html, {title} in the {p.name} palette.\n"
        f"  The tile-free drawing scaled by {decimals(scale)} and centred, its longest side spanning "
        f"{LIVE[0]} to {LIVE[1]} of the 256-unit view box.\n"
        f"  {frames_note}\n"
        f"  {REGENERATE}", 256, body))
    sources = {s: master for s in SIZES}
    if small:
        # Not scaled, which would move its edges off whole pixels: it is drawn on LIVE from the start.
        small_path = folder / f"{stem}-small.svg"
        small_path.write_text(document(
            f"  {app['name']} {icon}, simplified for the {SIZES[0]} to {SMALL_UP_TO} px frames: "
            f"{stem}.svg with heavier marks and fewer details.\n"
            f"  Drawn on the live area, {LIVE[0]} to {LIVE[1]}, with its straight edges on the 16-unit grid.\n"
            f"  {REGENERATE}", 32, tile_free(small, p)))
        sources.update({s: small_path for s in SIZES if s <= SMALL_UP_TO})

    frames = []
    for size in SIZES:
        png = folder / "png" / f"{stem}-{size}.png"
        subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(size), str(sources[size]), "-o", str(png)], check=True)
        frames.append((size, png.read_bytes()))
    write_ico(folder / f"{stem}.ico", frames)
    return variant, folder, scale


if __name__ == "__main__":
    unknown = [t for t in dict.fromkeys(sys.argv[1:]) if t != TARGET]
    if unknown:
        sys.exit(f"export.py: unknown target {', '.join(unknown)}; the only target is {TARGET}")
    for chosen in CHOSEN:
        variant, folder, scale = export(*chosen)
        print(f"{variant:7} -> {folder.relative_to(ROOT)}  (scaled by {decimals(scale)})")
