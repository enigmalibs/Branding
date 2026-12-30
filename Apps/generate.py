#!/usr/bin/env python3
"""
Generates the Enigma application icon variants and the page that shows them side by side.

Every icon is drawn on the Enigma.GitClient tile -- a #1E1F22 square of 240 units, inset by 8 and
rounded by 48, in a 256-unit view box -- and in one of the palettes below. A variant is named by its
application prefix, its shape letter and its palette number: MSI-A1 is the first Enigma.Msi shape in
the Classic palette.

Some drawings paint in the tile's colour to let the tile show through a hole or a gap. Those that
export.py exports without the tile also take cut=True, which cuts those parts out instead.

    python3 generate.py        writes <app>/<app>-<shape><palette>.svg and preview.html next to it
"""
import html
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TILE = "#1E1F22"
TILE_RECT = f'<rect x="8" y="8" width="240" height="240" rx="48" fill="{TILE}"/>'


class Palette:
    """main: the body. shade: its darker side. deep: marks drawn on main. accent: the one highlight.
    light: a lit face or a page."""

    def __init__(self, number, name, main, shade, deep, accent, light):
        self.number, self.name = number, name
        self.main, self.shade, self.deep, self.accent, self.light = main, shade, deep, accent, light


PALETTES = [
    Palette(1, "Classic", "#3574F0", "#2558C4", "#2D56A8", "#3FB950", "#CFDDFB"),
    Palette(2, "Soft", "#6A9BF4", "#4F7FDB", "#4A72C4", "#63C77D", "#D9E5FC"),
    Palette(3, "Sky & Mint", "#9DC4F5", "#74A3E6", "#5F8BCB", "#93DDBA", "#E1EDFD"),
    Palette(4, "Lavender & Peach", "#B8A6F2", "#957FE0", "#7F6AC6", "#FFB894", "#EAE4FD"),
    Palette(5, "Mint & Pink", "#93DDBA", "#68C29A", "#4FA581", "#F4A2C0", "#DDF5EA"),
    Palette(6, "Peach & Sky", "#FFB894", "#F2956A", "#D97A50", "#9DC4F5", "#FFE6D9"),
]


# --- geometry helpers ---------------------------------------------------------------------------

def n(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def poly(points, fill):
    d = "M" + "L".join(f"{n(x)} {n(y)}" for x, y in points) + "Z"
    return f'<path d="{d}" fill="{fill}"/>'


def cube(cx, cy, r):
    """The six corners and the centre of an isometric cube whose outline has radius r."""
    w = r * math.cos(math.pi / 6)
    return {
        "T": (cx, cy - r), "UR": (cx + w, cy - r / 2), "LR": (cx + w, cy + r / 2), "B": (cx, cy + r),
        "LL": (cx - w, cy + r / 2), "UL": (cx - w, cy - r / 2), "C": (cx, cy),
    }


def cube_faces(v, p):
    # The silhouette goes first, so the anti-aliased seams between faces show a face colour, not the tile.
    return [
        poly([v["T"], v["UR"], v["LR"], v["B"], v["LL"], v["UL"]], p.main),
        poly([v["T"], v["UR"], v["C"], v["UL"]], p.light),
        poly([v["UL"], v["C"], v["B"], v["LL"]], p.main),
        poly([v["C"], v["UR"], v["LR"], v["B"]], p.shade),
    ]


def folder(x, y, w, h, tab, r, fill):
    """A folder silhouette: a tab of width `tab` on the top left, sloping down to the body."""
    th = 14
    d = (f"M{x} {y + r}A{r} {r} 0 0 1 {x + r} {y}H{x + tab}L{x + tab + th} {y + th}H{x + w - r}"
         f"A{r} {r} 0 0 1 {x + w} {y + th + r}V{y + h - r}A{r} {r} 0 0 1 {x + w - r} {y + h}"
         f"H{x + r}A{r} {r} 0 0 1 {x} {y + h - r}Z")
    return f'<path d="{d}" fill="{fill}"/>'


def page(p):
    return [
        f'<path d="M74 44H158L194 80V200A12 12 0 0 1 182 212H74A12 12 0 0 1 62 200V56A12 12 0 0 1 74 44Z" fill="{p.main}"/>',
        f'<path d="M158 44V80H194Z" fill="{p.shade}"/>',
    ]


def pt(xy):
    return f"{n(xy[0])} {n(xy[1])}"


def circle_d(cx, cy, r):
    """A circle as path data, to combine with others in an even-odd path."""
    return f"M{n(cx - r)} {n(cy)}A{n(r)} {n(r)} 0 1 0 {n(cx + r)} {n(cy)}A{n(r)} {n(r)} 0 1 0 {n(cx - r)} {n(cy)}Z"


def rounded_rect_d(x, y, w, h, r):
    """<rect x y width height rx> as path data, to combine with others in an even-odd path."""
    return (f"M{n(x + r)} {n(y)}H{n(x + w - r)}A{n(r)} {n(r)} 0 0 1 {n(x + w)} {n(y + r)}V{n(y + h - r)}"
            f"A{n(r)} {n(r)} 0 0 1 {n(x + w - r)} {n(y + h)}H{n(x + r)}A{n(r)} {n(r)} 0 0 1 {n(x)} {n(y + h - r)}"
            f"V{n(y + r)}A{n(r)} {n(r)} 0 0 1 {n(x + r)} {n(y)}Z")


# An outline is a closed list of segments: ("L", start, end) or ("A", centre, radius, from, to), an arc
# turning from angle `from` to the larger angle `to` -- clockwise on screen, where y points down.

def rounded_rect_outline(x, y, w, h, r):
    q = math.pi / 2
    return [
        ("L", (x + r, y), (x + w - r, y)), ("A", (x + w - r, y + r), r, -q, 0),
        ("L", (x + w, y + r), (x + w, y + h - r)), ("A", (x + w - r, y + h - r), r, 0, q),
        ("L", (x + w - r, y + h), (x + r, y + h)), ("A", (x + r, y + h - r), r, q, 2 * q),
        ("L", (x, y + h - r), (x, y + r)), ("A", (x + r, y + r), r, 2 * q, 3 * q),
    ]


def polygon_outline(points):
    return [("L", a, b) for a, b in zip(points, points[1:] + points[:1])]


def _along(seg, t):
    if seg[0] == "L":
        (x0, y0), (x1, y1) = seg[1:]
        return (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t)
    _, (cx, cy), r, a0, a1 = seg
    a = a0 + (a1 - a0) * t
    return (cx + r * math.cos(a), cy + r * math.sin(a))


def _crossings(seg, c, radius):
    """Where seg crosses the circle (c, radius), as positions along it strictly between 0 and 1."""
    if seg[0] == "L":
        (x0, y0), (x1, y1) = seg[1:]
        dx, dy, fx, fy = x1 - x0, y1 - y0, x0 - c[0], y0 - c[1]
        a, b, k = dx * dx + dy * dy, 2 * (fx * dx + fy * dy), fx * fx + fy * fy - radius * radius
        disc = b * b - 4 * a * k
        if disc <= 0:
            return []
        ts = [(-b - math.sqrt(disc)) / (2 * a), (-b + math.sqrt(disc)) / (2 * a)]
    else:
        _, o, r, a0, a1 = seg
        d = math.dist(o, c)
        if d == 0 or d >= r + radius or d <= abs(r - radius):
            return []
        toward = math.atan2(c[1] - o[1], c[0] - o[0])
        spread = math.acos((r * r + d * d - radius * radius) / (2 * r * d))
        ts = [((toward + s * spread - a0) % (2 * math.pi)) / (a1 - a0) for s in (-1, 1)]
    return sorted(t for t in ts if 0 < t < 1)


def subtract_circle(outline, c, radius):
    """Path data for the shape inside `outline` minus the disc (c, radius), exactly: the part of the
    outline outside the circle, closed by the circle's arc. The circle must cross the outline twice."""
    hits = [(i, t) for i, seg in enumerate(outline) for t in _crossings(seg, c, radius)]
    if len(hits) != 2:
        raise ValueError(f"the circle crosses the outline {len(hits)} times, not twice")
    (i0, t0), (i1, t1) = hits
    probe = _along(outline[i0], (t0 + (t1 if i1 == i0 else 1)) / 2)
    (si, st), (ei, et) = hits if math.dist(probe, c) > radius else hits[::-1]
    start = _along(outline[si], st)
    d, i, t = f"M{pt(start)}", si, st
    while True:
        seg = outline[i]
        last = i == ei and (i != si or t < et)
        stop = et if last else 1
        end = _along(seg, stop)
        if seg[0] == "L":
            d += f"L{pt(end)}"
        else:
            d += f"A{n(seg[2])} {n(seg[2])} 0 {int((seg[4] - seg[3]) * (stop - t) > math.pi)} 1 {pt(end)}"
        if last:
            break
        i, t = (i + 1) % len(outline), 0
    # The arc closing the shape bounds a hole, so it turns the other way round from the outline.
    corners = [_along(seg, 0) for seg in outline]
    clockwise = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(corners, corners[1:] + corners[:1])) > 0
    at_end = math.atan2(end[1] - c[1], end[0] - c[0])
    at_start = math.atan2(start[1] - c[1], start[0] - c[0])
    span = ((at_end - at_start) if clockwise else (at_start - at_end)) % (2 * math.pi)
    return d + f"A{n(radius)} {n(radius)} 0 {int(span > math.pi)} {0 if clockwise else 1} {pt(start)}Z"


def stroke(d, color, width, cap="butt", join="miter"):
    return (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}"'
            + (f' stroke-linecap="{cap}"' if cap != "butt" else "")
            + (f' stroke-linejoin="{join}"' if join != "miter" else "") + "/>")


# --- Enigma.GitClient -----------------------------------------------------------------------------

def git_branch(p, cut=False):
    # The current icon, unchanged in the Classic palette. Cut, the ring's hole is left empty, so the main
    # line starts inside the ring's stroke instead of at its centre.
    line, hole = ("M92 83.5V192", "none") if cut else ("M92 64V192", TILE)
    return [
        stroke(line, p.main, 18),
        stroke("M92 192H136A32 32 0 0 0 168 160V128", p.accent, 18),
        f'<circle cx="92" cy="128" r="26" fill="{p.main}"/>',
        f'<circle cx="92" cy="192" r="26" fill="{p.main}"/>',
        f'<circle cx="168" cy="128" r="22" fill="{p.accent}"/>',
        f'<circle cx="92" cy="64" r="19.5" fill="{hole}" stroke="{p.main}" stroke-width="13"/>',
    ]


def git_merge(p):
    return [
        stroke("M92 192H136A32 32 0 0 0 168 160V96A32 32 0 0 0 136 64H92", p.accent, 18),
        stroke("M92 64V192", p.main, 18),
        f'<circle cx="92" cy="128" r="24" fill="{p.main}"/>',
        f'<circle cx="92" cy="192" r="26" fill="{p.main}"/>',
        f'<circle cx="168" cy="128" r="22" fill="{p.accent}"/>',
        f'<circle cx="92" cy="64" r="19.5" fill="{TILE}" stroke="{p.main}" stroke-width="13"/>',
    ]


def git_fork(p):
    return [
        stroke("M128 192C128 146 172 152 172 112V72", p.accent, 18),
        stroke("M128 192C128 146 84 152 84 112V72", p.main, 18),
        f'<circle cx="128" cy="192" r="26" fill="{p.main}"/>',
        f'<circle cx="84" cy="68" r="22" fill="{p.main}"/>',
        f'<circle cx="172" cy="68" r="19.5" fill="{TILE}" stroke="{p.accent}" stroke-width="13"/>',
    ]


def git_history(p):
    return [
        stroke("M72 64V192", p.main, 14),
        stroke("M72 184H90A22 22 0 0 0 112 162V128", p.accent, 14),
        *(f'<circle cx="72" cy="{y}" r="17" fill="{p.main}"/>' for y in (72, 128, 184)),
        f'<circle cx="112" cy="128" r="15" fill="{p.accent}"/>',
        f'<rect x="140" y="64" width="72" height="16" rx="8" fill="{p.shade}"/>',
        f'<rect x="140" y="120" width="56" height="16" rx="8" fill="{p.accent}"/>',
        f'<rect x="140" y="176" width="64" height="16" rx="8" fill="{p.shade}"/>',
    ]


# --- Enigma.Msi -----------------------------------------------------------------------------------

def msi_taped_cube(p):
    v = cube(128, 128, 88)
    half = 11
    m = ((v["UL"][0] + v["C"][0]) / 2, (v["UL"][1] + v["C"][1]) / 2)
    o = (math.cos(math.pi / 6) * half, 0.5 * half)
    a, b = (m[0] - o[0], m[1] - o[1]), (m[0] + o[0], m[1] + o[1])
    back = (v["T"][0] - v["UL"][0], v["T"][1] - v["UL"][1])
    down = (0, 88)
    return cube_faces(v, p) + [
        poly([a, b, add(b, back), add(a, back)], p.accent),
        poly([a, b, add(b, down), add(a, down)], p.accent),
    ]


def msi_checked_box(p):
    return [
        f'<rect x="44" y="56" width="168" height="38" rx="12" fill="{p.main}"/>',
        f'<path d="M56 102H200V186A16 16 0 0 1 184 202H72A16 16 0 0 1 56 186Z" fill="{p.main}"/>',
        f'<rect x="100" y="122" width="56" height="16" rx="8" fill="{p.deep}"/>',
        f'<circle cx="190" cy="186" r="36" fill="{p.accent}" stroke="{TILE}" stroke-width="10"/>',
        stroke("M173 187L185 199L207 175", TILE, 12, "round", "round"),
    ]


def msi_dropping_cube(p):
    v = cube(128, 152, 66)
    arrow = "M117 28H139V74H162L128 110L94 74H117Z"
    return cube_faces(v, p) + [
        f'<path d="{arrow}" fill="none" stroke="{TILE}" stroke-width="14" stroke-linejoin="round"/>',
        f'<path d="{arrow}" fill="{p.accent}"/>',
    ]


# --- Enigma.Launchpad -----------------------------------------------------------------------------

def launchpad_rocket(p, cut=False):
    body = "M128 34C153 52 164 84 164 120V170H92V120C92 84 103 52 128 34Z"
    window = ([f'<path d="{body}{circle_d(128, 100, 16)}" fill="{p.main}" fill-rule="evenodd"/>'] if cut else
              [f'<path d="{body}" fill="{p.main}"/>', f'<circle cx="128" cy="100" r="16" fill="{TILE}"/>'])
    return [
        '<g transform="translate(6 -6) rotate(45 128 128)">',
        f'<path d="M94 126L66 156V190L94 170Z" fill="{p.shade}"/>',
        f'<path d="M162 126L190 156V190L162 170Z" fill="{p.shade}"/>',
        *window,
        f'<path d="M106 180H150C150 198 142 210 128 226C114 210 106 198 106 180Z" fill="{p.accent}"/>',
        "</g>",
    ]


def launchpad_grid(p):
    out = []
    for row, y in enumerate((54, 108, 162)):
        for col, x in enumerate((54, 108, 162)):
            fill = p.accent if (row, col) == (0, 2) else p.main
            out.append(f'<rect x="{x}" y="{y}" width="40" height="40" rx="12" fill="{fill}"/>')
    return out


def launchpad_launch_tile(p):
    return [
        f'<rect x="56" y="56" width="64" height="64" rx="18" fill="{p.main}"/>',
        f'<rect x="56" y="136" width="64" height="64" rx="18" fill="{p.main}"/>',
        f'<rect x="136" y="136" width="64" height="64" rx="18" fill="{p.main}"/>',
        stroke("M144 112L194 62M156 60H196V100", p.accent, 18, "round", "round"),
    ]


# --- Enigma.MarkdownEditor ------------------------------------------------------------------------

# The Markdown mark (github.com/dcurtis/markdown-mark), in its 208 x 128 box: the M and the arrow.
MARK_M = "M30 98V30h20l20 25 20-25h20v68H90V59L70 84 50 59v39z"
MARK_ARROW = "M155 98l-30-33h20V30h20v35h20z"


def markdown_outline_mark(p):
    return [
        '<g transform="translate(34.4 70.4) scale(0.9)">',
        f'<rect x="5" y="5" width="198" height="118" rx="12" fill="none" stroke="{p.main}" stroke-width="12"/>',
        f'<path d="{MARK_M}" fill="{p.main}"/>',
        f'<path d="{MARK_ARROW}" fill="{p.accent}"/>',
        "</g>",
    ]


def markdown_split_mark(p):
    # The M on the left in a main block, the arrow on the right in an accent block.
    m_box, a_box, k = (30, 30, 80, 68), (125, 30, 40, 68), 0.86

    def place(path, box, cx):
        x, y, w, h = box
        return (f'<path d="{path}" fill="{TILE}" transform="translate({n(cx - (x + w / 2) * k)} '
                f'{n(128 - (y + h / 2) * k)}) scale({k})"/>')

    return [
        f'<path d="M50 72H146V184H50A18 18 0 0 1 32 166V90A18 18 0 0 1 50 72Z" fill="{p.main}"/>',
        f'<path d="M154 72H206A18 18 0 0 1 224 90V166A18 18 0 0 1 206 184H154Z" fill="{p.accent}"/>',
        place(MARK_M, m_box, 89),
        place(MARK_ARROW, a_box, 189),
    ]


def markdown_heading_page(p):
    return page(p) + [
        stroke("M93 90V126M109 90V126M80 101H122M80 115H122", p.accent, 8),
        f'<rect x="130" y="100" width="44" height="16" rx="5" fill="{p.deep}"/>',
        f'<rect x="82" y="142" width="92" height="12" rx="4" fill="{p.deep}"/>',
        f'<rect x="82" y="164" width="76" height="12" rx="4" fill="{p.deep}"/>',
        f'<rect x="82" y="186" width="56" height="12" rx="4" fill="{p.deep}"/>',
    ]


def markdown_split_view(p):
    return [
        f'<rect x="36" y="56" width="184" height="144" rx="18" fill="{p.main}"/>',
        f'<rect x="134" y="70" width="72" height="116" rx="8" fill="{p.light}"/>',
        f'<rect x="52" y="78" width="66" height="12" rx="4" fill="{p.deep}"/>',
        f'<rect x="52" y="102" width="52" height="12" rx="4" fill="{p.deep}"/>',
        f'<rect x="52" y="126" width="62" height="12" rx="4" fill="{p.deep}"/>',
        f'<rect x="52" y="150" width="40" height="12" rx="4" fill="{p.deep}"/>',
        f'<rect x="146" y="82" width="48" height="16" rx="5" fill="{p.accent}"/>',
        f'<rect x="146" y="110" width="48" height="10" rx="4" fill="{p.main}"/>',
        f'<rect x="146" y="130" width="36" height="10" rx="4" fill="{p.main}"/>',
        f'<rect x="146" y="150" width="44" height="10" rx="4" fill="{p.main}"/>',
    ]


# --- Enigma.TextEditor ----------------------------------------------------------------------------

def text_page_cursor(p):
    return page(p) + [
        f'<rect x="82" y="100" width="92" height="12" rx="4" fill="{p.deep}"/>',
        f'<rect x="82" y="124" width="68" height="12" rx="4" fill="{p.deep}"/>',
        f'<rect x="82" y="148" width="84" height="12" rx="4" fill="{p.deep}"/>',
        f'<rect x="82" y="172" width="40" height="12" rx="4" fill="{p.deep}"/>',
        f'<rect x="128" y="164" width="18" height="28" rx="3" fill="{p.accent}"/>',
    ]


def text_vim_window(p):
    return [
        f'<rect x="40" y="52" width="176" height="152" rx="16" fill="{p.main}"/>',
        f'<path d="M56 52H72V174H40V68A16 16 0 0 1 56 52Z" fill="{p.shade}"/>',
        f'<path d="M40 174H216V188A16 16 0 0 1 200 204H56A16 16 0 0 1 40 188Z" fill="{p.deep}"/>',
        f'<rect x="52" y="182" width="40" height="14" rx="7" fill="{p.accent}"/>',
        *(f'<rect x="50" y="{y + 2}" width="12" height="8" rx="3" fill="{p.main}"/>' for y in (72, 96, 120, 144)),
        f'<rect x="84" y="72" width="100" height="12" rx="4" fill="{p.deep}"/>',
        f'<rect x="84" y="96" width="60" height="12" rx="4" fill="{p.deep}"/>',
        f'<rect x="84" y="120" width="112" height="12" rx="4" fill="{p.deep}"/>',
        f'<rect x="84" y="144" width="44" height="12" rx="4" fill="{p.deep}"/>',
        f'<rect x="150" y="88" width="16" height="28" rx="3" fill="{p.accent}"/>',
    ]


def text_braces_cursor(p):
    brace = ("M102 52H92A16 16 0 0 0 76 68V106A22 22 0 0 1 54 128A22 22 0 0 1 76 150V188A16 16 0 0 0 92 204H102"
             "M154 52H164A16 16 0 0 1 180 68V106A22 22 0 0 0 202 128A22 22 0 0 0 180 150V188A16 16 0 0 1 164 204H154")
    return [
        stroke(brace, p.main, 18),
        f'<rect x="116" y="98" width="24" height="60" rx="4" fill="{p.accent}"/>',
    ]


# --- Enigma.FileExplorer --------------------------------------------------------------------------

def explorer_listing(p):
    return [
        f'<path d="M60 60H98Q104 60 108 64L122 78H196A12 12 0 0 1 208 90V184A12 12 0 0 1 196 196H60A12 12 0 0 1 48 184V72A12 12 0 0 1 60 60Z" fill="{p.shade}"/>',
        f'<rect x="48" y="98" width="160" height="98" rx="12" fill="{p.main}"/>',
        f'<rect x="64" y="114" width="128" height="18" rx="5" fill="{p.deep}"/>',
        f'<rect x="64" y="138" width="128" height="18" rx="5" fill="{p.accent}"/>',
        f'<rect x="64" y="162" width="128" height="18" rx="5" fill="{p.deep}"/>',
    ]


def explorer_tree(p):
    return [
        stroke("M76 100V164A20 20 0 0 0 96 184H120M76 132H120", p.shade, 14),
        folder(44, 42, 72, 58, 30, 10, p.main),
        folder(120, 110, 88, 46, 34, 10, p.main),
        folder(120, 162, 88, 46, 34, 10, p.accent),
    ]


def explorer_search(p):
    return [
        f'<path d="M52 52H88Q94 52 98 56L110 68H172A12 12 0 0 1 184 80V168A12 12 0 0 1 172 180H52A12 12 0 0 1 40 168V64A12 12 0 0 1 52 52Z" fill="{p.shade}"/>',
        f'<rect x="40" y="88" width="144" height="92" rx="12" fill="{p.main}"/>',
        f'<circle cx="164" cy="160" r="52" fill="{TILE}"/>',
        f'<circle cx="164" cy="160" r="30" fill="{TILE}" stroke="{p.accent}" stroke-width="16"/>',
        stroke("M192 188L214 210", p.accent, 18, "round"),
    ]


def explorer_dual_pane(p):
    out = [f'<rect x="36" y="52" width="184" height="152" rx="18" fill="{p.main}"/>']
    for x, widths, lit in ((48, (60, 44, 52, 36), None), (132, (60, 60, 40, 50), 1)):
        out.append(f'<rect x="{x}" y="64" width="76" height="128" rx="9" fill="{p.deep}"/>')
        for i, w in enumerate(widths):
            out.append(f'<rect x="{x + 8}" y="{76 + i * 28}" width="{w}" height="14" rx="5" '
                       f'fill="{p.accent if i == lit else p.main}"/>')
    return out


def explorer_open_folder(p):
    return [
        folder(36, 50, 164, 146, 58, 12, p.shade),
        f'<rect x="64" y="72" width="116" height="92" rx="8" fill="{p.accent}"/>',
        f'<path d="M66 112H218L198 192H42Z" fill="{p.main}" stroke="{p.main}" stroke-width="12" stroke-linejoin="round"/>',
    ]


def explorer_folder_grid(p):
    return [folder(x, y, 68, 56, 26, 9, p.accent if (x, y) == (136, 62) else p.main)
            for y in (62, 138) for x in (52, 136)]


# --- Enigma.HardCopy ------------------------------------------------------------------------------

def qr(x, y, u, gap, fg, bg, accent):
    """A stylised QR code on a 7 x 7 grid of pitch u: three finder patterns three modules wide, a few
    data modules, and the alignment pattern in the bottom right corner, in the accent. bg fills the
    finder patterns' holes; None cuts them out."""
    out = []
    f = 3 * u - gap
    for cx, cy in ((0, 0), (4, 0), (0, 4)):
        fx, fy = x + cx * u + gap / 2, y + cy * u + gap / 2
        if bg is None:
            ring = rounded_rect_d(fx, fy, f, f, f * 0.24) + rounded_rect_d(fx + f * 0.18, fy + f * 0.18, f * 0.64, f * 0.64, f * 0.14)
            out.append(f'<path d="{ring}" fill="{fg}" fill-rule="evenodd"/>')
        else:
            out += [
                f'<rect x="{n(fx)}" y="{n(fy)}" width="{n(f)}" height="{n(f)}" rx="{n(f * 0.24)}" fill="{fg}"/>',
                f'<rect x="{n(fx + f * 0.18)}" y="{n(fy + f * 0.18)}" width="{n(f * 0.64)}" height="{n(f * 0.64)}" rx="{n(f * 0.14)}" fill="{bg}"/>',
            ]
        out.append(f'<rect x="{n(fx + f * 0.33)}" y="{n(fy + f * 0.33)}" width="{n(f * 0.34)}" height="{n(f * 0.34)}" rx="{n(f * 0.08)}" fill="{fg}"/>')
    m = u - gap
    for c, r in ((3, 0), (3, 2), (0, 3), (1, 3), (3, 3), (5, 3), (6, 3), (3, 4), (4, 4), (6, 4), (3, 6), (4, 6)):
        out.append(f'<rect x="{n(x + c * u + gap / 2)}" y="{n(y + r * u + gap / 2)}" width="{n(m)}" height="{n(m)}" '
                   f'rx="{n(m * 0.25)}" fill="{fg}"/>')
    a = 2 * u - gap
    out.append(f'<rect x="{n(x + 5 * u + gap / 2)}" y="{n(y + 5 * u + gap / 2)}" width="{n(a)}" height="{n(a)}" '
               f'rx="{n(a * 0.25)}" fill="{accent}"/>')
    return out


def hardcopy_qr_page(p):
    return [
        f'<path d="M74 44H158L194 80V200A12 12 0 0 1 182 212H74A12 12 0 0 1 62 200V56A12 12 0 0 1 74 44Z" fill="{p.light}"/>',
        f'<path d="M158 44V80H194Z" fill="{p.shade}"/>',
        *qr(84.25, 82, 12.5, 2.5, p.main, p.light, p.accent),
        f'<rect x="82" y="182" width="92" height="9" rx="4" fill="{p.main}"/>',
        f'<rect x="82" y="197" width="58" height="9" rx="4" fill="{p.main}"/>',
    ]


def hardcopy_qr(p, cut=False):
    return qr(58, 58, 20, 4, p.main, None if cut else TILE, p.accent)


def hardcopy_printer(p):
    return [
        f'<path d="M84 44H172A8 8 0 0 1 180 52V100H76V52A8 8 0 0 1 84 44Z" fill="{p.light}"/>',
        f'<rect x="40" y="92" width="176" height="92" rx="22" fill="{p.main}"/>',
        f'<rect x="64" y="148" width="128" height="12" rx="6" fill="{p.deep}"/>',
        f'<circle cx="190" cy="118" r="8" fill="{p.accent}"/>',
        f'<path d="M76 156H180V212A8 8 0 0 1 172 220H84A8 8 0 0 1 76 212Z" fill="{p.light}"/>',
        *qr(103, 166, 7, 1.5, p.main, p.light, p.accent),
    ]


def hardcopy_paper_key(p):
    return [
        f'<path d="M74 44H158L194 80V200A12 12 0 0 1 182 212H74A12 12 0 0 1 62 200V56A12 12 0 0 1 74 44Z" fill="{p.light}"/>',
        f'<path d="M158 44V80H194Z" fill="{p.shade}"/>',
        *key(p, "translate(128 116) scale(0.64) translate(-128 -128) ", p.light),
        f'<rect x="82" y="178" width="92" height="10" rx="4" fill="{p.main}"/>',
        f'<rect x="82" y="196" width="58" height="10" rx="4" fill="{p.main}"/>',
    ]


def hardcopy_scan(p):
    corners = ("M44 88V64A20 20 0 0 1 64 44H88M168 44H192A20 20 0 0 1 212 64V88"
               "M212 168V192A20 20 0 0 1 192 212H168M88 212H64A20 20 0 0 1 44 192V168")
    return [
        stroke(corners, p.main, 14, "round"),
        *qr(79, 79, 14, 3, p.main, TILE, p.main),
        f'<rect x="54" y="121" width="148" height="14" rx="7" fill="{p.accent}" stroke="{TILE}" stroke-width="6"/>',
    ]


def hardcopy_finder(p):
    u, gap, x0 = 33, 5, 48
    cell = lambda c, r, size=1, fill=p.main: (
        f'<rect x="{x0 + c * u}" y="{x0 + r * u}" width="{size * u - gap}" height="{size * u - gap}" '
        f'rx="{n((size * u - gap) * 0.24)}" fill="{fill}"/>')
    return [
        f'<rect x="48" y="48" width="94" height="94" rx="22" fill="{p.main}"/>',
        f'<rect x="64" y="64" width="62" height="62" rx="13" fill="{TILE}"/>',
        f'<rect x="78" y="78" width="34" height="34" rx="8" fill="{p.main}"/>',
        *(cell(c, r) for c, r in ((3, 0), (4, 1), (3, 2), (0, 3), (2, 3), (1, 4))),
        cell(3, 3, 2, p.accent),
    ]


# --- Enigma.Backup --------------------------------------------------------------------------------

def history_arrow(cx, cy, r, width, color):
    """A ring open on the left, turning back in time: its arrowhead at the upper end, pointing down."""
    at = lambda deg: (cx + r * math.cos(math.radians(deg)), cy + r * math.sin(math.radians(deg)))
    start, end = at(215), at(145)
    t = (math.sin(math.radians(215)), -math.cos(math.radians(215)))
    rad = (math.cos(math.radians(215)), math.sin(math.radians(215)))
    h = width * 4 / 3
    head = [(start[0] + h * rad[0], start[1] + h * rad[1]), (start[0] + h * 1.25 * t[0], start[1] + h * 1.25 * t[1]),
            (start[0] - h * rad[0], start[1] - h * rad[1])]
    return [stroke(f"M{n(start[0])} {n(start[1])}A{r} {r} 0 1 1 {n(end[0])} {n(end[1])}", color, width), poly(head, color)]


def backup_history(p):
    return history_arrow(128, 128, 72, 18, p.main) + [stroke("M128 92V128L154 146", p.accent, 16, "round", "round")]


def backup_zip(p):
    teeth = [f'<rect x="{112 if i % 2 == 0 else 128}" y="{50 + i * 13}" width="16" height="9" rx="3" fill="{p.deep}"/>'
             for i in range(6)]
    return page(p) + teeth + [
        f'<rect x="106" y="128" width="44" height="58" rx="12" fill="{p.accent}"/>',
        f'<rect x="119" y="152" width="18" height="22" rx="6" fill="{p.main}"/>',
    ]


def backup_vault(p):
    hub = (128, 122)
    spokes = "".join(f"M{hub[0]} {hub[1]}L{n(hub[0] + 32 * math.cos(math.radians(a)))} {n(hub[1] + 32 * math.sin(math.radians(a)))}"
                     for a in (-90, 30, 150))
    return [
        f'<rect x="62" y="190" width="28" height="22" rx="5" fill="{p.shade}"/>',
        f'<rect x="166" y="190" width="28" height="22" rx="5" fill="{p.shade}"/>',
        f'<rect x="40" y="40" width="176" height="160" rx="26" fill="{p.main}"/>',
        f'<rect x="58" y="58" width="140" height="124" rx="16" fill="{p.shade}"/>',
        f'<rect x="46" y="78" width="16" height="26" rx="5" fill="{p.deep}"/>',
        f'<rect x="46" y="136" width="16" height="26" rx="5" fill="{p.deep}"/>',
        f'<circle cx="{hub[0]}" cy="{hub[1]}" r="46" fill="{TILE}"/>',
        f'<circle cx="{hub[0]}" cy="{hub[1]}" r="32" fill="none" stroke="{p.accent}" stroke-width="10"/>',
        stroke(spokes, p.accent, 10, "round"),
        f'<circle cx="{hub[0]}" cy="{hub[1]}" r="11" fill="{p.accent}"/>',
    ]


def backup_locked_folder(p):
    return [
        f'<path d="M52 52H88Q94 52 98 56L110 68H172A12 12 0 0 1 184 80V168A12 12 0 0 1 172 180H52A12 12 0 0 1 40 168V64A12 12 0 0 1 52 52Z" fill="{p.shade}"/>',
        f'<rect x="40" y="88" width="144" height="92" rx="12" fill="{p.main}"/>',
        stroke("M154 162V146A18 18 0 0 1 190 146V162", TILE, 24),
        f'<rect x="140" y="156" width="64" height="52" rx="10" fill="{p.accent}" stroke="{TILE}" stroke-width="10"/>',
        stroke("M154 158V146A18 18 0 0 1 190 146V158", p.accent, 10),
        f'<circle cx="172" cy="178" r="7" fill="{TILE}"/>',
        f'<rect x="168.5" y="178" width="7" height="16" rx="3" fill="{TILE}"/>',
    ]


def backup_storage(p):
    band = lambda y: f"M56 {y}A72 22 0 0 0 200 {y}"
    return [
        f'<path d="M56 64V188A72 22 0 0 0 200 188V64Z" fill="{p.main}"/>',
        stroke(band(106) + band(148), TILE, 8),
        f'<ellipse cx="128" cy="64" rx="72" ry="22" fill="{p.accent}"/>',
    ]


def backup_shield(p):
    return [
        f'<path d="M128 40L198 64V122C198 166 170 196 128 214C86 196 58 166 58 122V64Z" fill="{p.main}" '
        f'stroke="{p.main}" stroke-width="12" stroke-linejoin="round"/>',
        *history_arrow(131, 124, 40, 12, TILE),
        stroke("M131 102V124L147 135", p.accent, 11, "round", "round"),
    ]


# --- Enigma.Licensing -----------------------------------------------------------------------------

def ribbon_tail(cx, cy, deg, length, half):
    a = math.radians(deg)
    d, o = (math.sin(a), math.cos(a)), (math.cos(a), -math.sin(a))
    at = lambda along, across: (cx + along * d[0] + across * o[0], cy + along * d[1] + across * o[1])
    return [at(0, -half), at(length, -half), at(length - 11, 0), at(length, half), at(0, half)]


def licensing_certificate(p, cut=False):
    seal = (174, 158)
    tails = [ribbon_tail(*seal, deg, 62, 10) for deg in (-20, 20)]
    tail_paths = ["M" + "L".join(f"{n(x)} {n(y)}" for x, y in t) + "Z" for t in tails]
    lines = [
        f'<rect x="54" y="76" width="96" height="16" rx="5" fill="{p.deep}"/>',
        f'<rect x="54" y="106" width="110" height="10" rx="4" fill="{p.deep}"/>',
        f'<rect x="54" y="126" width="72" height="10" rx="4" fill="{p.deep}"/>',
    ]
    if cut:
        # The seal's gap ring reaches 35 from its centre; the tails' outline only ever lay on the tile,
        # below the certificate, so cutting the gap out of the certificate and the tails is enough.
        gap = 35
        return [
            f'<path d="{subtract_circle(rounded_rect_outline(34, 54, 188, 124, 14), seal, gap)}" fill="{p.main}"/>',
            *lines,
            *(f'<path d="{subtract_circle(polygon_outline(t), seal, gap)}" fill="{p.accent}"/>' for t in tails),
            f'<path d="{circle_d(*seal, 25)}{circle_d(*seal, 19.5)}{circle_d(*seal, 14.5)}" fill="{p.accent}" '
            f'fill-rule="evenodd"/>',
        ]
    return [
        f'<rect x="34" y="54" width="188" height="124" rx="14" fill="{p.main}"/>',
        *lines,
        *(f'<path d="{d}" fill="none" stroke="{TILE}" stroke-width="10" stroke-linejoin="round"/>' for d in tail_paths),
        *(f'<path d="{d}" fill="{p.accent}"/>' for d in tail_paths),
        f'<circle cx="{seal[0]}" cy="{seal[1]}" r="30" fill="{p.accent}" stroke="{TILE}" stroke-width="10"/>',
        f'<circle cx="{seal[0]}" cy="{seal[1]}" r="17" fill="none" stroke="{TILE}" stroke-width="5"/>',
    ]


def key(p, transform, hole):
    return [
        f'<g transform="{transform}rotate(-45 128 128) translate(8 -6)">',
        f'<path d="M100 116H202V166H182V140H170V158H152V140H100Z" fill="{p.main}"/>',
        f'<circle cx="72" cy="128" r="40" fill="{p.accent}"/>',
        f'<circle cx="64" cy="128" r="15" fill="{hole}"/>',
        "</g>",
    ]


def licensing_key(p):
    return key(p, "", TILE)


def licensing_seal(p):
    points = [(128 + (86 if i % 2 == 0 else 74) * math.cos(math.pi * i / 12),
               128 + (86 if i % 2 == 0 else 74) * math.sin(math.pi * i / 12)) for i in range(24)]
    d = "M" + "L".join(f"{n(x)} {n(y)}" for x, y in points) + "Z"
    return [
        f'<path d="{d}" fill="{p.main}" stroke="{p.main}" stroke-width="12" stroke-linejoin="round"/>',
        f'<circle cx="128" cy="128" r="56" fill="{p.accent}"/>',
        stroke("M100 130L120 150L158 110", TILE, 18, "round", "round"),
    ]


def licensing_signed_page(p):
    return page(p) + [
        stroke("M90 92H80V140H90M166 92H176V140H166", p.deep, 8),
        f'<rect x="96" y="100" width="48" height="10" rx="4" fill="{p.deep}"/>',
        f'<rect x="96" y="122" width="62" height="10" rx="4" fill="{p.deep}"/>',
        stroke("M80 186C88 162 104 160 100 180C97 196 112 174 122 170C128 168 126 186 134 184C142 182 150 172 178 172",
               p.accent, 8, "round", "round"),
    ]


# --- Enigma.WorkTracker ---------------------------------------------------------------------------
# Drawn without the tile's colour: a hole is cut out of its shape, so export.py takes any of them as is.

def tick(x, y, size, color, width):
    """A tick whose corner is at (x, y), its long arm rising to the right."""
    return stroke(f"M{n(x - size * 0.45)} {n(y - size * 0.45)}L{n(x)} {n(y)}L{n(x + size)} {n(y - size)}",
                  color, width, "round", "round")


def tracker_checklist(p):
    clip = rounded_rect_d(92, 36, 72, 32, 12) + rounded_rect_d(116, 44, 24, 8, 4)
    out = [
        f'<rect x="54" y="52" width="148" height="168" rx="20" fill="{p.main}"/>',
        f'<path d="{clip}" fill="{p.shade}" fill-rule="evenodd"/>',
        f'<rect x="70" y="76" width="116" height="128" rx="10" fill="{p.light}"/>',
    ]
    for i, (y, w) in enumerate(((104, 52), (140, 40), (176, 48))):
        out.append(f'<rect x="118" y="{y - 6}" width="{w}" height="12" rx="6" fill="{p.main}"/>')
        out.append(tick(93, y + 7, 15, p.accent, 10) if i < 2 else
                   f'<rect x="85" y="{y - 10}" width="20" height="20" rx="5" fill="none" stroke="{p.main}" stroke-width="6"/>')
    return out


def tracker_board(p):
    out = [f'<rect x="36" y="52" width="184" height="152" rx="20" fill="{p.main}"/>']
    for x, cards in ((50, 3), (106, 1), (162, 1)):
        out.append(f'<rect x="{x}" y="66" width="44" height="124" rx="10" fill="{p.shade}"/>')
        out += [f'<rect x="{x + 5}" y="{71 + i * 32}" width="34" height="26" rx="6" fill="{p.light}"/>' for i in range(cards)]
    # The card on the move, from the second column to the third, lifted off the board by a rim of main.
    lift = 'transform="rotate(-10 156 136)"'
    return out + [f'<rect x="125" y="109" width="62" height="54" rx="14" fill="{p.main}" {lift}/>',
                  f'<rect x="131" y="115" width="50" height="42" rx="9" fill="{p.accent}" {lift}/>']


def tracker_timeline(p):
    # Each follow-up is a speech bubble pointing at its date on the rail.
    out = [stroke("M128 40V216", p.shade, 12)]
    for i, (y, left) in enumerate(((68, False), (128, True), (188, False))):
        fill = p.accent if i == 0 else p.main
        x = 36 if left else 156
        # The pointer overlaps the bubble by 2 and turns the same way round as it, so the two fill as one.
        base, tip = (x + 62, x + 72) if left else (x + 2, x - 8)
        pointer = (f"M{base} {y - 11}L{tip} {y}L{base} {y + 11}Z" if left else
                   f"M{base} {y + 11}L{tip} {y}L{base} {y - 11}Z")
        out += [f'<path d="{rounded_rect_d(x, y - 26, 64, 52, 14)}{pointer}" fill="{fill}"/>',
                f'<circle cx="128" cy="{y}" r="13" fill="{fill}"/>']
        if i:
            out += [f'<rect x="{x + 12}" y="{y - 12}" width="36" height="9" rx="4.5" fill="{p.deep}"/>',
                    f'<rect x="{x + 12}" y="{y + 4}" width="24" height="9" rx="4.5" fill="{p.deep}"/>']
    return out


def tracker_calendar(p):
    days = [f'<rect x="{x}" y="{y}" width="36" height="36" rx="8" fill="{p.light}"/>'
            for y in (112, 164) for x in (60, 110, 160) if (x, y) != (160, 164)]
    return [
        f'<rect x="44" y="56" width="168" height="160" rx="20" fill="{p.main}"/>',
        f'<path d="M64 56H192A20 20 0 0 1 212 76V96H44V76A20 20 0 0 1 64 56Z" fill="{p.shade}"/>',
        *(f'<rect x="{x}" y="40" width="16" height="36" rx="8" fill="{p.light}"/>' for x in (80, 160)),
        *days,
        # The due day.
        f'<rect x="160" y="164" width="36" height="36" rx="8" fill="{p.accent}"/>',
        tick(173.6, 190, 16, p.deep, 7),
    ]


def tracker_progress(p):
    # Three quarters done, from the top round to the left; the track shows what is left.
    return [
        f'<circle cx="128" cy="128" r="68" fill="none" stroke="{p.shade}" stroke-width="28"/>',
        stroke("M128 60A68 68 0 1 1 60 128", p.main, 28, "round"),
        tick(118, 146, 36, p.accent, 18),
    ]


def tracker_stack(p):
    # Project, topic and task: the task in front, ticked.
    return [
        f'<rect x="76" y="40" width="104" height="80" rx="14" fill="{p.deep}"/>',
        f'<rect x="60" y="60" width="136" height="80" rx="16" fill="{p.shade}"/>',
        f'<rect x="44" y="82" width="168" height="134" rx="18" fill="{p.main}"/>',
        f'<circle cx="88" cy="149" r="24" fill="{p.accent}"/>',
        tick(84, 157, 14, p.deep, 8),
        f'<rect x="126" y="130" width="62" height="12" rx="6" fill="{p.deep}"/>',
        f'<rect x="126" y="156" width="42" height="12" rx="6" fill="{p.deep}"/>',
    ]


# --- Enigma.Draw ----------------------------------------------------------------------------------
# Drawn without the tile's colour, like Enigma.WorkTracker, so export.py takes any of them as is.

def arrow_head(x, y, dx, dy, length, half, color):
    """A filled arrowhead whose tip is at (x, y), pointing along the unit direction (dx, dy)."""
    bx, by = x - dx * length, y - dy * length
    return poly([(x, y), (bx - dy * half, by + dx * half), (bx + dy * half, by - dx * half)], color)


def draw_flowchart(p):
    # Start, a decision, and the two steps it branches to. The connectors stop where their heads begin.
    line, head, half = 12, 16, 13
    return [
        f'<rect x="82" y="36" width="92" height="36" rx="18" fill="{p.main}"/>',
        stroke(f"M128 72V{94 - head}", p.shade, line),
        arrow_head(128, 94, 0, 1, head, half, p.shade),
        poly([(128, 94), (166, 132), (128, 170), (90, 132)], p.accent),
        stroke(f"M90 132H66V{182 - head}", p.shade, line),
        stroke(f"M166 132H190V{182 - head}", p.shade, line),
        arrow_head(66, 182, 0, 1, head, half, p.shade),
        arrow_head(190, 182, 0, 1, head, half, p.shade),
        f'<rect x="36" y="182" width="60" height="38" rx="9" fill="{p.main}"/>',
        f'<rect x="160" y="182" width="60" height="38" rx="9" fill="{p.main}"/>',
    ]


def draw_shapes(p):
    # The shape palette's basics, overlapping: a square behind, a circle, and the triangle in front.
    return [
        f'<rect x="38" y="42" width="100" height="100" rx="16" fill="{p.shade}"/>',
        f'<circle cx="166" cy="102" r="54" fill="{p.main}"/>',
        # Rounded by a stroke of its own colour.
        f'<path d="M128 112L196 212H60Z" fill="{p.accent}" stroke="{p.accent}" stroke-width="16" stroke-linejoin="round"/>',
    ]


def draw_selection(p):
    # A circle in its selection frame: a handle on each corner and side, the rotate handle above. The handles
    # are light with a rim of main, so they read on a light desktop as on the tile.
    x0, y0, x1, y1, h = 62, 74, 194, 206, 11
    handles = [(x, y) for y in (y0, (y0 + y1) / 2, y1) for x in (x0, (x0 + x1) / 2, x1) if (x, y) != (128, 140)]
    return [
        f'<circle cx="128" cy="140" r="52" fill="{p.main}"/>',
        f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="none" stroke="{p.shade}" stroke-width="6"/>',
        stroke(f"M128 {y0}V58", p.shade, 6),
        *(f'<rect x="{n(x - h)}" y="{n(y - h)}" width="{2 * h}" height="{2 * h}" rx="5" fill="{p.light}" '
          f'stroke="{p.shade}" stroke-width="5"/>' for x, y in handles),
        f'<circle cx="128" cy="46" r="13" fill="{p.accent}"/>',
    ]


def pencil(tip, length, half, p):
    """A pencil whose tip is at `tip`, its body rising to the upper right at 45 degrees: lead, wood, the
    body in the accent and its end in deep."""
    ux, uy = math.sqrt(0.5), -math.sqrt(0.5)
    vx, vy = -uy, ux

    def at(s, w):
        return (tip[0] + ux * s + vx * w, tip[1] + uy * s + vy * w)

    cone, lead, end = length * 0.27, length * 0.1, length * 0.16
    return [
        poly([at(0, 0), at(cone, half), at(cone, -half)], p.light),
        poly([at(0, 0), at(lead, half * lead / cone), at(lead, -half * lead / cone)], p.deep),
        poly([at(cone, half), at(length - end, half), at(length - end, -half), at(cone, -half)], p.accent),
        # The end, rounded: a quarter of its width for the radius.
        f'<path d="M{pt(at(length - end, half))}L{pt(at(length - half / 2, half))}'
        f'A{n(half / 2)} {n(half / 2)} 0 0 0 {pt(at(length, half / 2))}L{pt(at(length, -half / 2))}'
        f'A{n(half / 2)} {n(half / 2)} 0 0 0 {pt(at(length - half / 2, -half))}L{pt(at(length - end, -half))}Z" '
        f'fill="{p.deep}"/>',
    ]


def draw_pencil(p):
    # A shape, and the connector the pencil is drawing out of it, ending under the pencil's tip.
    tip = (52, 188)
    return [
        f'<rect x="152" y="154" width="68" height="68" rx="14" fill="{p.main}"/>',
        stroke(f"M152 {tip[1]}H{tip[0] + 8}", p.shade, 12),
        *pencil(tip, 196, 22, p),
    ]


def uml_class(x, y, w, h, p):
    """A UML class: its name compartment in shade, then two compartments of one member each, split by a rule."""
    r, head = 12, 26
    return [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{p.main}"/>',
        f'<path d="M{x} {y + r}A{r} {r} 0 0 1 {x + r} {y}H{x + w - r}A{r} {r} 0 0 1 {x + w} {y + r}V{y + head}'
        f'H{x}Z" fill="{p.shade}"/>',
        f'<rect x="{x + 12}" y="{y + 36}" width="{w - 30}" height="10" rx="5" fill="{p.deep}"/>',
        f'<rect x="{x}" y="{y + 56}" width="{w}" height="5" fill="{p.shade}"/>',
        f'<rect x="{x + 12}" y="{y + 70}" width="{w - 44}" height="10" rx="5" fill="{p.deep}"/>',
    ]


def draw_class_diagram(p):
    # The child class, below on the left, inherits from the parent above on the right: the line leaves the
    # child's side and climbs to the parent, where the hollow head points up at it.
    head, half = 28, 18
    return [
        *uml_class(132, 36, 88, 92, p),
        *uml_class(36, 128, 88, 92, p),
        stroke(f"M124 176H176V{128 + head}", p.shade, 10),
        f'<path d="M176 128L{176 + half} {128 + head}H{176 - half}Z" fill="none" stroke="{p.accent}" '
        f'stroke-width="8" stroke-linejoin="round"/>',
    ]


def draw_page(p):
    # An .edraw page: a step, a decision in the accent, and a second step, joined by connectors.
    return [
        *page(p),
        f'<rect x="84" y="70" width="56" height="34" rx="8" fill="{p.light}"/>',
        stroke("M112 104V136", p.light, 8),
        poly([(112, 130), (140, 158), (112, 186), (84, 158)], p.accent),
        stroke("M140 158H156V176", p.light, 8),
        f'<rect x="132" y="176" width="48" height="24" rx="6" fill="{p.light}"/>',
    ]


# --- Enigma.Tasks ---------------------------------------------------------------------------------
# Drawn without the tile's colour, like Enigma.WorkTracker, so export.py takes any of them as is.

def tick_d(x, y, size, width):
    """The outline of tick(x, y, size, ..., width) as path data, to cut a tick out of an even-odd path."""
    half, short, long, k = width / 2, size * 0.45 * math.sqrt(2), size * math.sqrt(2), math.sqrt(0.5)

    def at(u, v):
        # u runs along the short arm, down to the corner; v along the long arm, up from it.
        return pt((x + (u + v) * k, y + (u - v) * k))

    arc = f"A{n(half)} {n(half)} 0 0 0 "
    return (f"M{at(-short, -half)}L{at(0, -half)}{arc}{at(half, 0)}L{at(half, long)}{arc}{at(-half, long)}"
            f"L{at(-half, half)}L{at(-short, half)}{arc}{at(-short, -half)}Z")


def tasks_checklist(p):
    # Three items without a sheet: the ticks and the open box's middle are cut out.
    out = []
    for i, (y, w) in enumerate(((36, 116), (102, 88), (168, 104))):
        box = rounded_rect_d(36, y, 52, 52, 14)
        hole = tick_d(57, y + 37, 18, 10) if i < 2 else rounded_rect_d(47, y + 11, 30, 30, 5)
        out += [f'<path d="{box}{hole}" fill="{p.accent if i < 2 else p.main}" fill-rule="evenodd"/>',
                f'<rect x="104" y="{y + 14}" width="{w}" height="24" rx="12" fill="{p.main}"/>']
    return out


def tasks_category(p):
    # A category as the application shows it: a card, its name in the heading, its items below.
    out = [
        f'<rect x="44" y="36" width="168" height="184" rx="20" fill="{p.main}"/>',
        f'<path d="M64 36H192A20 20 0 0 1 212 56V84H44V56A20 20 0 0 1 64 36Z" fill="{p.shade}"/>',
        f'<rect x="64" y="53" width="76" height="14" rx="7" fill="{p.light}"/>',
    ]
    for i, (y, w) in enumerate(((112, 84), (150, 60), (188, 76))):
        out.append(f'<rect x="108" y="{y - 6}" width="{w}" height="12" rx="6" fill="{p.deep}"/>')
        out.append(tick(75, y + 9, 18, p.accent, 11) if i < 2 else
                   f'<rect x="67" y="{y - 10}" width="20" height="20" rx="5" fill="none" stroke="{p.deep}" stroke-width="7"/>')
    return out


def tasks_checkbox(p):
    # The box is open at its upper right corner, where the tick's long arm leaves it.
    return [
        stroke("M150 54H78A28 28 0 0 0 50 82V178A28 28 0 0 0 78 206H174A28 28 0 0 0 202 178V136", p.main, 28, "round"),
        tick(120, 152, 86, p.accent, 30),
    ]


def tasks_suitcase(p):
    # The tick is cut out of the badge and of the suitcase under it.
    mark = tick_d(119, 163, 30, 14)
    return [
        stroke("M94 84V62A18 18 0 0 1 112 44H144A18 18 0 0 1 162 62V84", p.shade, 16),
        *(f'<rect x="{x}" y="200" width="28" height="20" rx="8" fill="{p.deep}"/>' for x in (60, 168)),
        f'<path d="{rounded_rect_d(36, 76, 184, 136, 24)}{mark}" fill="{p.main}" fill-rule="evenodd"/>',
        *(f'<rect x="{x}" y="76" width="16" height="136" fill="{p.shade}"/>' for x in (60, 180)),
        f'<path d="{circle_d(128, 146, 40)}{mark}" fill="{p.accent}" fill-rule="evenodd"/>',
    ]


def tasks_reuse(p):
    # Two arrows chasing each other clockwise round the tick. Each head's base overlaps its arc's end by a degree.
    r, half = 78, 23
    out = []

    def at(deg, radius):
        a = math.radians(deg)
        return (128 + radius * math.cos(a), 128 + radius * math.sin(a))

    for start, color in ((194, p.main), (14, p.shade)):
        end = start + 134
        out += [stroke(f"M{pt(at(start, r))}A{r} {r} 0 0 1 {pt(at(end, r))}", color, 22),
                poly([at(end - 1, r - half), at(end - 1, r + half), at(end + 27, r)], color)]
    return out + [tick(117, 154, 44, p.accent, 24)]


def tasks_bag(p):
    # The handle passes behind the bag's rim and comes down its front, there in deep.
    return [
        stroke("M92 108V76A36 36 0 0 1 164 76V108", p.shade, 16, "round"),
        f'<path d="M66 84H190A14 14 0 0 1 204 97L213 203A16 16 0 0 1 197 220H59A16 16 0 0 1 43 203L52 97A14 14 0 0 1 66 84Z" fill="{p.main}"/>',
        stroke("M92 84V108M164 84V108", p.deep, 16, "round"),
        tick(115, 190, 50, p.accent, 22),
    ]


# --- Enigma.Core ----------------------------------------------------------------------------------
# A cryptography library: each shape is one thing it does. Drawn without the tile's colour, like
# Enigma.WorkTracker, so export.py takes any of them as is.

def keyhole_d(cx, cy, r, half, bottom):
    """A keyhole as path data: a circle at (cx, cy) running into a slot that widens to `half` at `bottom`."""
    neck = r * 0.5
    y = cy + math.sqrt(r * r - neck * neck)
    return (f"M{n(cx - neck)} {n(y)}A{n(r)} {n(r)} 0 1 1 {n(cx + neck)} {n(y)}"
            f"L{n(cx + half)} {n(bottom)}H{n(cx - half)}Z")


def core_padlock(p):
    # The keyhole is cut out of the disc and of the body under it.
    hole = keyhole_d(128, 156, 13, 11, 188)
    return [
        stroke("M84 120V88A44 44 0 0 1 172 88V120", p.shade, 24),
        f'<path d="{rounded_rect_d(48, 108, 160, 112, 26)}{hole}" fill="{p.main}" fill-rule="evenodd"/>',
        f'<path d="{circle_d(128, 164, 40)}{hole}" fill="{p.accent}" fill-rule="evenodd"/>',
    ]


def crossed_key(deg, color, gap=0):
    """A key through (128, 122), its bow at the bottom before it turns by `deg`, its teeth on the outer side.
    `gap` leaves its shaft open that far on each side of that point, for the other key to pass."""
    bow, r, half, end = 76, 38, 12, 98
    neck = bow - r + 4
    shaft = [(-end, -gap), (gap, neck)] if gap else [(-end, neck)]
    return [
        f'<g transform="translate(128 122) rotate({deg})">',
        f'<path d="{circle_d(0, bow, r)}{circle_d(0, bow + 6, 14)}" fill="{color}" fill-rule="evenodd"/>',
        *(f'<rect x="{-half}" y="{a}" width="{2 * half}" height="{b - a}" fill="{color}"/>' for a, b in shaft),
        *(f'<rect x="{0 if deg > 0 else -half - w}" y="{y}" width="{half + w}" height="18" fill="{color}"/>'
          for y, w in ((-end, 22), (30 - end, 16))),
        "</g>",
    ]


def core_key_pair(p):
    # The public key, in the accent, passes over the private one.
    return crossed_key(-45, p.main, 20) + crossed_key(45, p.accent)


def core_cipher_block(p):
    # AES's state, four bytes by four. ShiftRows gathers the diagonal into one column.
    size, pitch = 38, 48
    return [f'<rect x="{37 + col * pitch}" y="{37 + row * pitch}" width="{size}" height="{size}" rx="10" '
            f'fill="{p.accent if row == col else p.main if col > row else p.shade}"/>'
            for row in range(4) for col in range(4)]


def core_fingerprint(p):
    # Four ridges 26 apart round one centre, broken where a finger's ridges break; the loop is in the accent.
    cx, cy, width = 128, 122, 15

    def arch(r, start, end, left=None, right=None):
        # An arc over the top, 180 to 360 degrees at most, with a leg down to y = left or right at a full end.
        a, b = ((cx + r * math.cos(math.radians(t)), cy + r * math.sin(math.radians(t))) for t in (start, end))
        return ((f"M{pt(a)}" if left is None else f"M{n(cx - r)} {left}V{cy}")
                + f"A{r} {r} 0 0 1 {pt(b)}" + ("" if right is None else f"V{right}"))

    return [
        stroke(arch(78, 180, 222, left=158) + arch(78, 246, 360, right=170), p.main, width, "round"),
        stroke(arch(52, 180, 318, left=194) + f"M{cx + 52} 128V196", p.main, width, "round"),
        stroke(arch(26, 180, 360, left=210, right=166), p.accent, width, "round"),
        stroke(f"M{cx} 124V212M{cx + 26} 194V208", p.main, width, "round"),
    ]


def core_lattice(p):
    # Nine points of a lattice, and a short vector from the middle one to a neighbour that no line joins to it.
    b1, b2, r = (58, 0), (20, 64), 16

    def at(i, j):
        return (128 + i * b1[0] + j * b2[0], 128 + i * b1[1] + j * b2[1])

    lines = "".join(f"M{pt(at(-1, k))}L{pt(at(1, k))}M{pt(at(k, -1))}L{pt(at(k, 1))}" for k in (-1, 0, 1))
    start, goal = at(0, 0), at(1, -1)
    length, head = math.dist(start, goal), 30
    dx, dy = (goal[0] - start[0]) / length, (goal[1] - start[1]) / length

    def along(d):
        return (start[0] + dx * d, start[1] + dy * d)

    # The arrow's tip touches the goal's rim.
    tip = along(length - r)
    return [
        stroke(lines, p.shade, 8),
        *(f'<circle cx="{n(x)}" cy="{n(y)}" r="{r}" fill="{p.main}"/>'
          for x, y in (at(i, j) for j in (-1, 0, 1) for i in (-1, 0, 1) if (i, j) != (0, 0))),
        f'<circle cx="{start[0]}" cy="{start[1]}" r="{r}" fill="{p.accent}"/>',
        stroke(f"M{pt(start)}L{pt(along(length - r - head + 1))}", p.accent, 14),
        arrow_head(*tip, dx, dy, head, 20, p.accent),
    ]


def core_one_time_code(p):
    # Six masked digits; the ring round them runs down clockwise from the top, the time left in the accent.
    r, left = 80, math.radians(-90 + 130)
    end = (128 + r * math.cos(left), 128 + r * math.sin(left))
    return [
        f'<circle cx="128" cy="128" r="{r}" fill="none" stroke="{p.shade}" stroke-width="20"/>',
        stroke(f"M{pt(end)}A{r} {r} 0 1 1 128 {128 - r}", p.accent, 20, "round"),
        *(f'<circle cx="{x}" cy="{y}" r="14" fill="{p.main}"/>' for y in (107, 149) for x in (88, 128, 168)),
    ]


# --- Enigma.Icons ---------------------------------------------------------------------------------
# Three libraries under one icon: the icon model and SVG parser, the artwork, the renderer. Drawn without
# the tile's colour, like Enigma.WorkTracker, so export.py takes any of them as is.

def rounded_poly_d(points, r):
    """A polygon as path data, its corners rounded by r, or by r[i] at points[i]."""
    out = []
    for i, c in enumerate(points):
        a, b = points[i - 1], points[(i + 1) % len(points)]
        radius = r[i] if isinstance(r, list) else r
        la, lb = math.dist(a, c), math.dist(b, c)
        u, v = ((a[0] - c[0]) / la, (a[1] - c[1]) / la), ((b[0] - c[0]) / lb, (b[1] - c[1]) / lb)
        t = radius / math.tan(math.acos(u[0] * v[0] + u[1] * v[1]) / 2)
        # On screen, where y points down, u x v is negative at a corner that turns clockwise.
        sweep = int(u[0] * v[1] - u[1] * v[0] < 0)
        out.append(f"{pt((c[0] + u[0] * t, c[1] + u[1] * t))}"
                   f"A{n(radius)} {n(radius)} 0 0 {sweep} {pt((c[0] + v[0] * t, c[1] + v[1] * t))}")
    return "M" + "L".join(out) + "Z"


def star_d(cx, cy, r, tip=6, turn=0):
    """A five-pointed star as path data, its points r away from (cx, cy) before `tip` rounds them, turned
    clockwise by `turn` degrees."""
    points = []
    for i in range(10):
        a, d = math.radians(turn - 90 + 36 * i), r if i % 2 == 0 else r * 0.52
        points.append((cx + d * math.cos(a), cy + d * math.sin(a)))
    return rounded_poly_d(points, [tip, tip / 2] * 5)


def heart_d(cx, cy, h, tip=0):
    """A heart as path data: a square standing on its corner, h from its centre (cx, cy) to each corner, with
    a half disc on each upper side. `tip` rounds its lower corner."""
    r, k = h * math.sqrt(0.5), tip * math.sqrt(0.5)
    end = f"A{n(tip)} {n(tip)} 0 0 1 {pt((cx - k, cy + h - k))}" if tip else ""
    return (f"M{pt((cx + k, cy + h - k))}{end}L{pt((cx - h, cy))}A{n(r)} {n(r)} 0 0 1 {pt((cx, cy - h))}"
            f"A{n(r)} {n(r)} 0 0 1 {pt((cx + h, cy))}Z")


def icons_set(p):
    # Four glyphs with four different outlines, so they still tell apart at 16 px.
    house = rounded_poly_d([(78, 34), (122, 74), (122, 118), (34, 118), (34, 74)], [8, 8, 10, 10, 8])
    return [
        f'<path d="{house}M66 118V98A12 12 0 0 1 90 98V118Z" fill="{p.main}" fill-rule="evenodd"/>',
        f'<path d="{heart_d(178, 80, 36, 6)}" fill="{p.accent}"/>',
        f'<path d="{star_d(78, 182, 48)}" fill="{p.shade}"/>',
        f'<path d="M172 138A42 42 0 1 0 220 186A34 34 0 0 1 172 138Z" fill="{p.main}"/>',
    ]


def icons_path(p):
    # The heart's own anchors, and one more selected on its right lobe, its handles along the tangent there.
    cx, cy, h, size, reach = 117, 142, 63, 30, 30
    sx, sy = cx + h, cy - h
    ends = [(sx + k * reach, sy + k * reach) for k in (-1, 1)]
    return [
        stroke(heart_d(cx, cy, h), p.main, 18),
        *(f'<rect x="{n(x - size / 2)}" y="{n(y - size / 2)}" width="{size}" height="{size}" rx="7" fill="{p.shade}"/>'
          for x, y in ((cx, cy - h), (cx + h, cy), (cx, cy + h), (cx - h, cy))),
        stroke(f"M{pt(ends[0])}L{pt(ends[1])}", p.accent, 10),
        *(f'<circle cx="{n(x)}" cy="{n(y)}" r="12" fill="{p.accent}"/>' for x, y in ends),
        f'<rect x="{sx - 17}" y="{sy - 17}" width="34" height="34" rx="8" fill="{p.accent}"/>',
    ]


def icons_markup(p):
    return [
        stroke("M80 72L44 128L80 184", p.main, 24, "round", "round"),
        stroke("M176 72L212 128L176 184", p.main, 24, "round", "round"),
        f'<path d="{star_d(128, 132, 54)}" fill="{p.accent}"/>',
    ]


def icons_weights(p):
    return [
        stroke(star_d(104, 108, 68, 8), p.main, 18, "round", "round"),
        f'<path d="{star_d(158, 160, 70, 9)}" fill="{p.accent}"/>',
    ]


def icons_pack(p):
    # Three tiles, one per library, stepping back to the top right.
    return [
        *(f'<rect x="{x}" y="{y}" width="124" height="124" rx="28" fill="{color}"/>'
          for x, y, color in ((96, 36, p.shade), (66, 66, p.accent), (36, 96, p.main))),
        f'<path d="{star_d(98, 161, 48)}" fill="{p.light}"/>',
    ]


def icons_cutout(p):
    # The star is cut out of the tile and lifted over its corner, which gives way to it.
    tile = subtract_circle(rounded_rect_outline(36, 66, 154, 154, 34), (174, 84), 57)
    return [
        f'<path d="{tile}{star_d(98, 158, 48)}" fill="{p.main}" fill-rule="evenodd"/>',
        f'<path d="{star_d(174, 84, 48, turn=16)}" fill="{p.accent}"/>',
    ]


# --- Enigma.DataEncryption ------------------------------------------------------------------------
# A library that turns data into a container: a header anyone can read, then the encrypted payload. Drawn
# without the tile's colour, like Enigma.WorkTracker, so export.py takes any of them as is.

def encryption_byte_lock(p):
    # The container as a padlock's body: the header, then two rows of payload bytes.
    return [
        stroke("M84 112V88A44 44 0 0 1 172 88V112", p.shade, 24),
        f'<rect x="48" y="108" width="160" height="32" rx="10" fill="{p.accent}"/>',
        *(f'<rect x="{48 + col * 42}" y="{y}" width="34" height="32" rx="10" fill="{p.main}"/>'
          for y in (148, 188) for col in range(4)),
    ]


def encryption_envelope(p):
    # The flap follows the envelope's rounded corners; both give way to the seal, and the keyhole is cut out.
    x, y, w, h, r = 36, 60, 184, 136, 20
    seal, gap, q, k = (128, 138), 46, math.pi / 4, r * (1 - math.sqrt(0.5))
    left, right, tip = (x + k, y + k), (x + w - k, y + k), (128, 150)
    flap = [
        ("L", (x + r, y), (x + w - r, y)), ("A", (x + w - r, y + r), r, -2 * q, -q),
        ("L", right, tip), ("L", tip, left), ("A", (x + r, y + r), r, -3 * q, -2 * q),
    ]
    return [
        f'<path d="{rounded_rect_d(x, y, w, h, r)}{circle_d(*seal, gap)}" fill="{p.main}" fill-rule="evenodd"/>',
        f'<path d="{subtract_circle(flap, seal, gap)}" fill="{p.shade}"/>',
        f'<path d="{circle_d(*seal, 36)}{keyhole_d(128, 131, 11, 10, 160)}" fill="{p.accent}" fill-rule="evenodd"/>',
    ]


def encryption_strongbox(p):
    # The lid and the box are notched round the lock plate, which holds them together.
    lid = "M36 118V94A44 44 0 0 1 80 50H176A44 44 0 0 1 220 94V118H166V106A14 14 0 0 0 152 92H104A14 14 0 0 0 90 106V118Z"
    box = "M36 128H90V158A14 14 0 0 0 104 172H152A14 14 0 0 0 166 158V128H220V188A18 18 0 0 1 202 206H54A18 18 0 0 1 36 188Z"
    plate = rounded_rect_d(100, 102, 56, 60, 12) + keyhole_d(128, 126, 9.5, 8.5, 150)
    return [
        f'<path d="{lid}" fill="{p.shade}"/>',
        f'<path d="{box}" fill="{p.main}"/>',
        f'<path d="{plate}" fill="{p.accent}" fill-rule="evenodd"/>',
    ]


def encryption_page(p):
    # The page's top, the header, stays readable; the rest of it breaks up into bytes.
    return [
        f'<path d="M74 36H158L194 72V126H62V48A12 12 0 0 1 74 36Z" fill="{p.main}"/>',
        f'<path d="M158 36V72H194Z" fill="{p.shade}"/>',
        f'<rect x="80" y="64" width="58" height="14" rx="5" fill="{p.deep}"/>',
        f'<rect x="80" y="92" width="96" height="14" rx="5" fill="{p.deep}"/>',
        *(f'<rect x="{62 + col * 35}" y="{134 + row * 31}" width="27" height="24" rx="7" fill="{p.accent}"/>'
          for row, cols in enumerate(((0, 1, 2, 3), (0, 1, 3), (0, 2))) for col in cols),
    ]


def encryption_stream(p):
    # Three lines of text go in on the left and come out as bytes on the right.
    gate = rounded_rect_d(102, 44, 52, 168, 22) + keyhole_d(128, 117, 14, 13, 155)
    rows = (68, 116, 164)
    return [
        *(f'<rect x="34" y="{y}" width="58" height="24" rx="8" fill="{p.main}"/>' for y in rows),
        *(f'<rect x="{x}" y="{y}" width="24" height="24" rx="7" fill="{p.shade}"/>' for y in rows for x in (164, 198)),
        f'<path d="{gate}" fill="{p.accent}" fill-rule="evenodd"/>',
    ]


def encryption_hybrid(p):
    # Two discs, RSA and ML-KEM; the keyhole is cut out of what they share.
    r, half = 64, 32
    top, bottom = (128, 128 - math.sqrt(r * r - half * half)), (128, 128 + math.sqrt(r * r - half * half))
    lens = f"M{pt(top)}A{r} {r} 0 0 1 {pt(bottom)}A{r} {r} 0 0 1 {pt(top)}Z"
    hole = keyhole_d(128, 118, 13, 12, 152)
    return [f'<path d="{shape}{hole}" fill="{color}" fill-rule="evenodd"/>'
            for shape, color in ((circle_d(128 - half, 128, r), p.main), (circle_d(128 + half, 128, r), p.shade),
                                 (lens, p.accent))]


# --- Enigma.Avalonia.Desktop ----------------------------------------------------------------------
# A control library for desktop applications. Drawn without the tile's colour, like Enigma.WorkTracker, so
# export.py takes any of them as is; light stays inside the drawings, as it vanishes on a light desktop.

def crescent_d(cx, cy, r):
    """A moon as path data: the disc (cx, cy, r) minus a slightly smaller one to its upper right."""
    bite, q = r * 0.86, math.sqrt(0.5)
    d = r * 0.735
    along = (r * r - bite * bite + d * d) / (2 * d)
    across = math.sqrt(r * r - along * along)
    a, b = (((along + s * across) * q + cx, (s * across - along) * q + cy) for s in (-1, 1))
    return f"M{pt(a)}A{n(r)} {n(r)} 0 1 0 {pt(b)}A{n(bite)} {n(bite)} 0 0 1 {pt(a)}Z"


def dark_light_screen(x, y, w, h, r, sun, moon, size, p):
    """A screen showing the theme's two variants: light with an accent sun above its rising diagonal, dark
    with a moon below. `sun` and `moon` are their centres, `size` the sun's radius."""
    # Each half has its own outer edge, so neither shows round the other; the dark one reaches under the light
    # one along the diagonal, so that the seam between them does not show the body.
    k = r * (1 - math.sqrt(0.5))
    right, left, under = pt((x + w - k, y + k)), pt((x + k, y + h - k)), pt((x + w / 2 - 3, y + h / 2 - 3))
    dark = (f"M{right}A{r} {r} 0 0 1 {x + w} {y + r}V{y + h - r}A{r} {r} 0 0 1 {x + w - r} {y + h}"
            f"H{x + r}A{r} {r} 0 0 1 {left}L{under}Z")
    light = (f"M{left}A{r} {r} 0 0 1 {x} {y + h - r}V{y + r}A{r} {r} 0 0 1 {x + r} {y}"
             f"H{x + w - r}A{r} {r} 0 0 1 {right}Z")
    return [
        f'<path d="{dark}" fill="{p.deep}"/>',
        f'<path d="{light}" fill="{p.light}"/>',
        f'<circle cx="{sun[0]}" cy="{sun[1]}" r="{size}" fill="{p.accent}"/>',
        f'<path d="{crescent_d(*moon, size + 2)}" fill="{p.light}"/>',
    ]


def desktop_shell(p):
    # Three panels, apart where Enigma.TextEditor's window is one: the title bar, the navigation pane, the page.
    bar = "M52 46H204A16 16 0 0 1 220 62V78H36V62A16 16 0 0 1 52 46Z" + "".join(
        circle_d(x, 62, 5) for x in (166, 184, 202))
    return [
        f'<path d="{bar}" fill="{p.shade}" fill-rule="evenodd"/>',
        f'<path d="M36 86H100V210H52A16 16 0 0 1 36 194Z" fill="{p.main}"/>',
        f'<rect x="46" y="98" width="44" height="22" rx="7" fill="{p.accent}"/>',
        *(f'<rect x="46" y="{y}" width="44" height="14" rx="5" fill="{p.deep}"/>' for y in (132, 156, 180)),
        f'<path d="M108 86H220V194A16 16 0 0 1 204 210H108Z" fill="{p.main}"/>',
        f'<rect x="122" y="100" width="84" height="44" rx="8" fill="{p.light}"/>',
        f'<rect x="122" y="156" width="84" height="12" rx="4" fill="{p.deep}"/>',
        f'<rect x="122" y="178" width="56" height="12" rx="4" fill="{p.deep}"/>',
    ]


def desktop_dark_light(p):
    return [
        f'<rect x="112" y="170" width="32" height="34" fill="{p.shade}"/>',
        f'<rect x="80" y="198" width="96" height="16" rx="8" fill="{p.main}"/>',
        f'<rect x="34" y="42" width="188" height="136" rx="18" fill="{p.main}"/>',
        *dark_light_screen(48, 56, 160, 108, 8, (90, 91), (168, 129), 22, p),
    ]


def desktop_docking(p):
    # DockPosition's five zones: a tabbed pane in the centre, and an edge on each side of it.
    edges = ((82, 36, 92, 38, p.shade), (182, 82, 38, 92, p.accent), (82, 182, 92, 38, p.shade), (36, 82, 38, 92, p.shade))
    return [
        *(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{color}"/>' for x, y, w, h, color in edges),
        f'<rect x="82" y="82" width="92" height="92" rx="10" fill="{p.main}"/>',
        f'<rect x="94" y="94" width="36" height="16" rx="6" fill="{p.light}"/>',
        f'<rect x="136" y="94" width="26" height="16" rx="6" fill="{p.deep}"/>',
    ]


def desktop_ribbon(p):
    # The selected tab opens into the panel: a large button with its label, then four small ones.
    panel = ("M34 72A14 14 0 0 1 48 58H86A14 14 0 0 1 100 72V94H208A16 16 0 0 1 224 110V184A16 16 0 0 1 208 200H50"
             "A16 16 0 0 1 34 184Z")
    return [
        *(f'<rect x="{x}" y="62" width="50" height="22" rx="8" fill="{p.shade}"/>' for x in (112, 172)),
        f'<path d="{panel}" fill="{p.main}"/>',
        f'<rect x="50" y="74" width="34" height="12" rx="5" fill="{p.deep}"/>',
        f'<rect x="50" y="110" width="56" height="52" rx="12" fill="{p.accent}"/>',
        f'<rect x="58" y="172" width="40" height="12" rx="4" fill="{p.deep}"/>',
        f'<rect x="118" y="110" width="8" height="74" rx="4" fill="{p.shade}"/>',
        *(f'<rect x="{x}" y="{y}" width="30" height="32" rx="8" fill="{p.light}"/>' for x in (138, 178) for y in (110, 152)),
    ]


def desktop_dialog(p):
    # The window behind shows above and below the dialog only, which is wider.
    bar = "M68 40H188A16 16 0 0 1 204 56V84H52V56A16 16 0 0 1 68 40Z" + "".join(circle_d(x, 60, 6) for x in (72, 92, 112))
    return [
        f'<path d="{bar}" fill="{p.shade}" fill-rule="evenodd"/>',
        f'<path d="M52 198H204V200A16 16 0 0 1 188 216H68A16 16 0 0 1 52 200Z" fill="{p.shade}"/>',
        f'<rect x="34" y="94" width="188" height="94" rx="16" fill="{p.main}"/>',
        f'<rect x="50" y="110" width="76" height="14" rx="5" fill="{p.light}"/>',
        f'<rect x="50" y="132" width="140" height="10" rx="4" fill="{p.deep}"/>',
        f'<rect x="90" y="152" width="52" height="24" rx="8" fill="{p.deep}"/>',
        f'<rect x="152" y="152" width="56" height="24" rx="8" fill="{p.accent}"/>',
    ]


def desktop_controls(p):
    # A switch, its knob cut out, with its label; a slider; a drop-down.
    return [
        f'<path d="{rounded_rect_d(36, 38, 100, 52, 26)}{circle_d(110, 64, 17)}" fill="{p.accent}" fill-rule="evenodd"/>',
        f'<rect x="152" y="55" width="68" height="18" rx="7" fill="{p.shade}"/>',
        f'<rect x="36" y="119" width="184" height="18" rx="9" fill="{p.shade}"/>',
        f'<rect x="36" y="119" width="80" height="18" rx="9" fill="{p.main}"/>',
        f'<circle cx="112" cy="128" r="24" fill="{p.main}"/>',
        f'<rect x="36" y="166" width="184" height="52" rx="14" fill="{p.main}"/>',
        f'<rect x="54" y="184" width="76" height="16" rx="6" fill="{p.deep}"/>',
        stroke("M176 186L188 199L200 186", p.light, 11, "round", "round"),
    ]


# --- Enigma.Avalonia.Mobile -----------------------------------------------------------------------
# The desktop library's palette for phones, and no controls. Drawn like the desktop library's shapes, two of
# which have their pair here.

def mobile_screen(p):
    # desktop_shell on a phone: the same panels, the navigation pane become the bar at the bottom.
    top = "M74 78V58A24 24 0 0 1 98 34H158A24 24 0 0 1 182 58V78Z" + rounded_rect_d(108, 50, 40, 10, 5)
    return [
        f'<path d="{top}" fill="{p.shade}" fill-rule="evenodd"/>',
        f'<rect x="74" y="86" width="108" height="84" fill="{p.main}"/>',
        f'<rect x="86" y="96" width="84" height="32" rx="8" fill="{p.light}"/>',
        f'<rect x="86" y="138" width="84" height="10" rx="4" fill="{p.deep}"/>',
        f'<rect x="86" y="154" width="52" height="8" rx="4" fill="{p.deep}"/>',
        f'<path d="M74 178H182V198A24 24 0 0 1 158 222H98A24 24 0 0 1 74 198Z" fill="{p.main}"/>',
        f'<rect x="86" y="188" width="32" height="22" rx="7" fill="{p.accent}"/>',
        *(f'<rect x="{x}" y="191" width="18" height="16" rx="5" fill="{p.deep}"/>' for x in (125, 150)),
    ]


def mobile_dark_light(p):
    body = rounded_rect_d(74, 34, 108, 188, 24) + rounded_rect_d(112, 205, 32, 8, 4)
    return [
        f'<path d="{body}" fill="{p.main}" fill-rule="evenodd"/>',
        *dark_light_screen(86, 48, 84, 148, 10, (112, 84), (144, 160), 18, p),
    ]


def mobile_swatches(p):
    # Four chips turning on one rivet, their lower ends half discs round it, so that they all share that edge.
    x, y, r, top = 70, 188, 32, 36
    chip = (f"M{x - r} {y}V{top + 14}A14 14 0 0 1 {x - r + 14} {top}H{x + r - 14}A14 14 0 0 1 {x + r} {top + 14}V{y}"
            f"A{r} {r} 0 0 1 {x - r} {y}Z")
    return [
        *(f'<path d="{chip}" fill="{color}" transform="rotate({deg} {x} {y})"/>'
          for deg, color in ((90, p.deep), (60, p.shade), (30, p.main))),
        f'<path d="{chip}" fill="{p.accent}"/>',
        f'<circle cx="{x}" cy="{y}" r="11" fill="{p.light}"/>',
    ]


def ring_segment(r0, r1, start, end, gap, fill):
    """The part of a ring round (128, 128), from radius r0 to r1, between two angles in degrees, clockwise from
    the top, less half of `gap` at each end."""
    def at(r, deg, side):
        a = math.radians(deg - 90) + side * math.asin(gap / 2 / r)
        return pt((128 + r * math.cos(a), 128 + r * math.sin(a)))
    return (f'<path d="M{at(r1, start, 1)}A{r1} {r1} 0 0 1 {at(r1, end, -1)}L{at(r0, end, -1)}'
            f'A{r0} {r0} 0 0 0 {at(r0, start, 1)}Z" fill="{fill}"/>')


def mobile_ring(p):
    colors = (p.accent, p.main, p.shade, p.deep, p.shade, p.main)
    return [
        *(ring_segment(69, 94, 60 * i, 60 * i + 60, 8, color) for i, color in enumerate(colors)),
        f'<rect x="96" y="76" width="64" height="104" rx="14" fill="{p.main}"/>',
        f'<rect x="105" y="88" width="46" height="72" rx="5" fill="{p.light}"/>',
    ]


def mobile_roller(p):
    # The roller, wider than the phone, has painted its top in the accent.
    painted = "M56 100V56A22 22 0 0 1 78 34H134A22 22 0 0 1 156 56V100Z" + rounded_rect_d(90, 46, 32, 9, 4.5)
    rest = "M56 154H156V200A22 22 0 0 1 134 222H78A22 22 0 0 1 56 200Z" + rounded_rect_d(90, 202, 32, 9, 4.5)
    return [
        f'<path d="{painted}" fill="{p.accent}" fill-rule="evenodd"/>',
        f'<path d="{rest}" fill="{p.main}" fill-rule="evenodd"/>',
        stroke("M160 127H200V164", p.deep, 13, join="round"),
        f'<rect x="44" y="108" width="124" height="38" rx="10" fill="{p.shade}"/>',
        f'<rect x="187" y="156" width="26" height="66" rx="10" fill="{p.shade}"/>',
    ]


def mobile_companion(p):
    # The window gives way to the phone, 10 units clear of it. Both show the same accent.
    window = rounded_poly_d([(32, 46), (204, 46), (204, 84), (132, 84), (132, 186), (32, 186)], [16, 16, 4, 14, 4, 16])
    return [
        f'<path d="{window}" fill="{p.main}"/>',
        f'<path d="M48 46H188A16 16 0 0 1 204 62V74H32V62A16 16 0 0 1 48 46Z" fill="{p.shade}"/>',
        f'<rect x="46" y="90" width="72" height="34" rx="8" fill="{p.accent}"/>',
        f'<rect x="46" y="138" width="72" height="12" rx="4" fill="{p.deep}"/>',
        f'<rect x="46" y="160" width="48" height="12" rx="4" fill="{p.deep}"/>',
        f'<rect x="142" y="94" width="82" height="124" rx="16" fill="{p.main}"/>',
        f'<rect x="152" y="108" width="62" height="88" rx="6" fill="{p.light}"/>',
        f'<rect x="160" y="118" width="46" height="26" rx="6" fill="{p.accent}"/>',
        f'<rect x="160" y="154" width="46" height="10" rx="4" fill="{p.main}"/>',
        f'<rect x="160" y="172" width="30" height="10" rx="4" fill="{p.main}"/>',
    ]


APPS = [
    {
        "key": "git-client", "prefix": "GC", "name": "Enigma.GitClient",
        "about": "The reference: GC-A1 is the current icon.",
        "shapes": [
            ("A", "Branch", "The current icon: a line of commits and a branch leaving its base.", git_branch),
            ("B", "Merge", "The branch leaves the base commit and merges back into the head.", git_merge),
            ("C", "Fork", "One commit forking into two lines, the new one ending on a ring.", git_fork),
            ("D", "History", "The history graph beside its commit rows, the branch's row lit.", git_history),
        ],
    },
    {
        "key": "msi", "prefix": "MSI", "name": "Enigma.Msi",
        "about": "Builds Windows MSI installers from one declarative profile.",
        "shapes": [
            ("A", "Taped cube", "An isometric package with the accent tape across its lid and down its side.", msi_taped_cube),
            ("B", "Checked box", "An archive box with its lid, and a validated build badge on its corner.", msi_checked_box),
            ("C", "Into the box", "An accent arrow dropping onto an isometric package.", msi_dropping_cube),
        ],
    },
    {
        "key": "launchpad", "prefix": "LP", "name": "Enigma.Launchpad",
        "about": "A launcher for applications, folders, links and documents.",
        "shapes": [
            ("A", "Rocket", "A rocket climbing to the top right, its flame in the accent.", launchpad_rocket),
            ("B", "App grid", "Nine launcher tiles, one of them lit.", launchpad_grid),
            ("C", "Launch tile", "Three shortcuts and a launch arrow in place of the fourth.", launchpad_launch_tile),
        ],
    },
    {
        "key": "markdown-editor", "prefix": "MD", "name": "Enigma.MarkdownEditor",
        "about": "Markdown notes as files, with vim keys and a live preview.",
        "shapes": [
            ("A", "Outline mark", "The Markdown mark: a framed M and its arrow, the arrow in the accent.", markdown_outline_mark),
            ("B", "Split mark", "The Markdown mark in two solid blocks, M and arrow cut out of them.", markdown_split_mark),
            ("C", "Heading page", "A page opening on a # heading, then its paragraph.", markdown_heading_page),
            ("D", "Split view", "Source on the left, the rendered preview on the right.", markdown_split_view),
        ],
    },
    {
        "key": "text-editor", "prefix": "TE", "name": "Enigma.TextEditor", "family": "B",
        "about": "A text editor in Vim's normal mode.",
        "shapes": [
            ("A", "Page and cursor", "The current icon: a page of text with the block cursor at the end.", text_page_cursor),
            ("B", "Vim window", "An editor with its line gutter, a block cursor and the mode in the status line.", text_vim_window),
            ("C", "Braces", "A block cursor between braces.", text_braces_cursor),
        ],
    },
    {
        "key": "file-explorer", "prefix": "FE", "name": "Enigma.FileExplorer",
        "about": "A file explorer with a keyboard-driven listing.",
        "shapes": [
            ("A", "Folder listing", "The current icon: a folder holding a listing, the cursor row in the accent.", explorer_listing),
            ("B", "Tree", "A folder and its two children, joined like the GitClient history graph.", explorer_tree),
            ("C", "Search", "A folder under a magnifying glass.", explorer_search),
            ("D", "Dual pane", "Two listings side by side, the cursor row lit in the right one.", explorer_dual_pane),
            ("E", "Open folder", "An open folder, a file rising out of it in the accent.", explorer_open_folder),
            ("F", "Folder grid", "Four folders in an icon view, one of them selected.", explorer_folder_grid),
        ],
    },
    {
        "key": "hardcopy", "prefix": "HC", "name": "Enigma.HardCopy",
        "about": "Backs up small critical files to paper, as printed QR codes.",
        "shapes": [
            ("A", "QR page", "A printed page carrying a QR code, its alignment block in the accent.", hardcopy_qr_page),
            ("B", "QR code", "The code alone, filling the tile.", hardcopy_qr),
            ("C", "Printer", "A printer handing out a page with a code on it.", hardcopy_printer),
            ("D", "Paper key", "A key printed on a page: the private key, kept on paper.", hardcopy_paper_key),
            ("E", "Scan", "A code in a camera viewfinder, the scan line in the accent: the recovery.", hardcopy_scan),
            ("F", "Finder", "A close-up on one corner of a code: its finder pattern, bold at any size.", hardcopy_finder),
        ],
    },
    {
        "key": "backup", "prefix": "BK", "name": "Enigma.Backup",
        "about": "Packs files into compressed, optionally encrypted archives, and restores them.",
        "shapes": [
            ("A", "History", "An arrow turning back round a clock, its hands in the accent.", backup_history),
            ("B", "Zipped page", "A page closed by a zipper, the pull in the accent.", backup_zip),
            ("C", "Vault", "A safe whose dial is in the accent, for the encrypted archive.", backup_vault),
            ("D", "Locked folder", "A folder under an accent padlock: the encrypted backup.", backup_locked_folder),
            ("E", "Storage", "A storage cylinder in three layers, the newest on top in the accent.", backup_storage),
            ("F", "Shield", "A shield carrying the history arrow and the clock's hands.", backup_shield),
        ],
    },
    {
        "key": "licensing", "prefix": "LIC", "name": "Enigma.Licensing",
        "about": "Signs software licenses and checks them.",
        "shapes": [
            ("A", "Certificate", "A certificate with its seal and ribbons in the accent.", licensing_certificate),
            ("B", "Key", "A key, its bow in the accent.", licensing_key),
            ("C", "Seal", "A rosette seal with a check in the accent: a verified license.", licensing_seal),
            ("D", "Signed envelope", "A JSON page signed at the bottom in the accent.", licensing_signed_page),
        ],
    },
    {
        "key": "work-tracker", "prefix": "WT", "name": "Enigma.WorkTracker",
        "about": "Tracks work by project and topic: tasks, follow-ups, and what needs attention.",
        "shapes": [
            ("A", "Checklist", "A clipboard of tasks, two ticked in the accent, one still open.", tracker_checklist),
            ("B", "Board", "A Kanban board, one card in the accent moving to the next column.", tracker_board),
            ("C", "Timeline", "A topic's follow-ups on a timeline, the latest in the accent.", tracker_timeline),
            ("D", "Calendar", "A calendar page, the due day in the accent and ticked.", tracker_calendar),
            ("E", "Progress", "A ring three quarters done round an accent tick.", tracker_progress),
            ("F", "Stack", "Project, topic and task stacked, the task ticked in the accent.", tracker_stack),
        ],
    },
    {
        "key": "draw", "prefix": "DR", "name": "Enigma.Draw",
        "about": "A diagram editor: shapes, connectors, flowcharts and UML class diagrams.",
        "shapes": [
            ("A", "Flowchart", "A start, a decision in the accent, and the two steps it branches to.", draw_flowchart),
            ("B", "Shapes", "The shape palette's basics overlapping, the triangle in front in the accent.", draw_shapes),
            ("C", "Selection", "A shape in its selection frame, the rotate handle in the accent.", draw_selection),
            ("D", "Pencil", "A pencil in the accent drawing a connector out of a shape.", draw_pencil),
            ("E", "Class diagram", "Two UML classes, the child inheriting from the parent: a hollow head in the accent.", draw_class_diagram),
            ("F", "Diagram page", "A diagram file: a page holding a small flowchart, its decision in the accent.", draw_page),
        ],
    },
    {
        "key": "tasks", "prefix": "TK", "name": "Enigma.Tasks",
        "about": "Lists that get reused, on the desktop and on Android: tick the items off, then reset them for the next time.",
        "shapes": [
            ("A", "Checklist", "Three items, two ticked in the accent, one still open.", tasks_checklist),
            ("B", "Category", "A category's card: its heading, two items ticked in the accent, one still open.", tasks_category),
            ("C", "Checkbox", "One box, an accent tick breaking out of its corner.", tasks_checkbox),
            ("D", "Suitcase", "The packing list: a suitcase with a tick on an accent badge.", tasks_suitcase),
            ("E", "Reuse", "Two arrows round an accent tick: the list goes round again.", tasks_reuse),
            ("F", "Shopping bag", "The shopping list: a bag ticked in the accent.", tasks_bag),
        ],
    },
    {
        "key": "core", "prefix": "CO", "name": "Enigma.Core",
        "about": "A .NET cryptography library: ciphers, RSA and post-quantum keys, certificates, hashing and one-time passwords.",
        "shapes": [
            ("A", "Padlock", "Encryption: a closed padlock, its keyhole on an accent disc.", core_padlock),
            ("B", "Key pair", "RSA's two keys crossed: the private one, and the public one in the accent.", core_key_pair),
            ("C", "Cipher block", "A block cipher at work: AES's sixteen bytes, the diagonal it shifts into a column in the accent.", core_cipher_block),
            ("D", "Fingerprint", "Hashing: a digest is data's fingerprint, one ridge in the accent.", core_fingerprint),
            ("E", "Lattice", "Post-quantum keys: a lattice, and the short vector that is hard to find in the accent.", core_lattice),
            ("F", "One-time code", "Six masked digits in a countdown ring, the time left in the accent.", core_one_time_code),
        ],
    },
    {
        "key": "icons", "prefix": "IC", "name": "Enigma.Icons",
        "about": "Icons for .NET in three libraries that share this icon: the icon model and SVG parser, the Phosphor artwork, and the Avalonia renderer.",
        "shapes": [
            ("A", "Icon set", "Four glyphs, a house, a heart, a star and a moon, the heart in the accent.", icons_set),
            ("B", "Vector path", "A glyph as the path it is made of: its anchors, one selected in the accent with its handles.", icons_path),
            ("C", "Markup", "A glyph between angle brackets: SVG and XAML in, an icon out.", icons_markup),
            ("D", "Weights", "One glyph in two weights: line-drawn, and solid in the accent.", icons_weights),
            ("E", "Icon pack", "Three tiles stacked, one per library, a glyph on the front one.", icons_pack),
            ("F", "Cut-out", "A glyph in the accent lifted out of its tile: the artwork is interchangeable.", icons_cutout),
        ],
    },
    {
        "key": "data-encryption", "prefix": "DE", "name": "Enigma.DataEncryption",
        "about": "A .NET library that encrypts data and streams into a self-describing container, under a password, an RSA key, an ML-KEM key, or both keys together.",
        "shapes": [
            ("A", "Byte lock", "A padlock whose body is the container: the readable header in the accent, then the encrypted bytes.", encryption_byte_lock),
            ("B", "Sealed envelope", "The digital envelope: the data key travels with the data, under an accent seal only the right key opens.", encryption_envelope),
            ("C", "Strongbox", "The container as a chest, its lock plate in the accent.", encryption_strongbox),
            ("D", "Page to bytes", "A page whose header stays readable while the rest breaks up into encrypted bytes, in the accent.", encryption_page),
            ("E", "Stream", "Lines of text pass an accent lock and come out as bytes.", encryption_stream),
            ("F", "Hybrid", "RSA and ML-KEM overlapping, the keyhole in what they share: it takes both keys.", encryption_hybrid),
        ],
    },
    {
        "key": "avalonia-desktop", "prefix": "AD", "name": "Enigma.Avalonia.Desktop",
        "about": "A control library for Avalonia desktop applications: a navigation shell, a ribbon, a docking host, editors, dialogs and one theme, dark and light.",
        "shapes": [
            ("A", "Shell", "The navigation shell: a window's title bar, page and navigation pane, the selected item in the accent.", desktop_shell),
            ("B", "Dark and light", "The theme's two variants on one monitor, the sun in the accent.", desktop_dark_light),
            ("C", "Docking", "The five places a pane can drop: the centre of a group, or one of its edges, in the accent.", desktop_docking),
            ("D", "Ribbon", "A ribbon under its selected tab, its large button in the accent.", desktop_ribbon),
            ("E", "Dialog", "A content dialog over the window that opened it, its default button in the accent.", desktop_dialog),
            ("F", "Controls", "A switch, a slider and a drop-down, the switch turned on in the accent.", desktop_controls),
        ],
    },
    {
        "key": "avalonia-mobile", "prefix": "AM", "name": "Enigma.Avalonia.Mobile",
        "about": "The desktop library's palette, dark and light, for Avalonia applications on phones. Shapes A and B pair with the desktop library's.",
        "shapes": [
            ("A", "Screen", "An application on a phone, the selected item of its bottom bar in the accent. Pairs with AD-A.", mobile_screen),
            ("B", "Dark and light", "The two variants on a phone, which follows the device's setting, the sun in the accent. Pairs with AD-B.", mobile_dark_light),
            ("C", "Swatches", "The palette as a fan of colour chips, the front one in the accent.", mobile_swatches),
            ("D", "Colour ring", "A phone inside a ring of the palette's colours, one of them the accent.", mobile_ring),
            ("E", "Roller", "A paint roller passing over a phone, leaving it in the accent.", mobile_roller),
            ("F", "Companion", "A phone in front of a desktop window, the same accent on both: one palette, two libraries.", mobile_companion),
        ],
    },
]


# --- output ---------------------------------------------------------------------------------------

def svg(variant_id, title, body):
    inner = "\n".join("  " + line for line in body)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            f"<!-- {variant_id}: {title} -->\n"
            '<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">\n'
            f"  {TILE_RECT}\n{inner}\n</svg>\n")


def write_icons():
    variants = []
    for app in APPS:
        folder_path = ROOT / app["key"]
        folder_path.mkdir(exist_ok=True)
        for old in folder_path.glob("*.svg"):
            old.unlink()
        for letter, title, _, draw in app["shapes"]:
            for p in PALETTES:
                variant_id = f'{app["prefix"]}-{letter}{p.number}'
                rel = f'{app["key"]}/{app["key"]}-{letter}{p.number}.svg'
                (ROOT / rel).write_text(svg(variant_id, f'{app["name"]}, {title}, {p.name}', draw(p)), encoding="utf-8")
                variants.append(rel)
    return variants


def write_preview():
    e = html.escape
    legend = "".join(
        f'<div class="pal"><span class="num">{p.number}</span><b>{e(p.name)}</b>'
        + "".join(f'<i title="{role} {c}" style="background:{c}"></i>'
                  for role, c in (("main", p.main), ("shade", p.shade), ("deep", p.deep),
                                  ("accent", p.accent), ("light", p.light)))
        + "</div>" for p in PALETTES)

    family = "".join(
        f'<div class="fam"><span class="fam-label">{p.number} · {e(p.name)}</span><div class="dock">'
        + "".join(f'<figure><img src="{a["key"]}/{a["key"]}-{a.get("family", "A")}{p.number}.svg" alt="">'
                  f'<figcaption>{a["prefix"]}-{a.get("family", "A")}{p.number}</figcaption></figure>' for a in APPS)
        + "</div></div>" for p in PALETTES)

    sections = []
    for app in APPS:
        rows = []
        for letter, title, desc, _ in app["shapes"]:
            first = f'{app["key"]}/{app["key"]}-{letter}1.svg'
            sizes = "".join(f'<img src="{first}" width="{s}" height="{s}" alt="" title="{s} px">'
                            for s in (64, 48, 32, 24, 16))
            cells = "".join(
                f'<button class="cell" data-id="{app["prefix"]}-{letter}{p.number}" title="{e(p.name)}">'
                f'<img src="{app["key"]}/{app["key"]}-{letter}{p.number}.svg" alt="{app["prefix"]}-{letter}{p.number}">'
                f'<span>{app["prefix"]}-{letter}{p.number}</span></button>' for p in PALETTES)
            rows.append(f'<div class="row"><div class="meta"><h3><span class="letter">{letter}</span>{e(title)}</h3>'
                        f'<p>{e(desc)}</p><div class="sizes">{sizes}</div></div><div class="cells">{cells}</div></div>')
        sections.append(f'<section id="{app["key"]}"><header><h2>{e(app["name"])}</h2><p>{e(app["about"])}</p>'
                        f'</header>{"".join(rows)}</section>')

    nav = "".join(f'<a href="#{a["key"]}">{e(a["name"].removeprefix("Enigma."))}</a>' for a in APPS)
    page_html = PAGE.replace("{{LEGEND}}", legend).replace("{{FAMILY}}", family) \
        .replace("{{SECTIONS}}", "".join(sections)).replace("{{NAV}}", nav) \
        .replace("{{APPCOUNT}}", str(len(APPS))).replace("{{COUNT}}", str(sum(len(a["shapes"]) for a in APPS) * len(PALETTES)))
    (ROOT / "preview.html").write_text(page_html, encoding="utf-8")


PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Enigma App Icons</title>
<style>
  :root {
    --bg: #F7F6FB; --card: #FFFFFF; --text: #2E2A3A; --muted: #7A7590; --border: #E7E4F0;
    --pick: #3574F0; --dock: #ECEAF3;
  }
  @media (prefers-color-scheme: dark) {
    :root:not([data-theme="light"]) {
      --bg: #17161C; --card: #211F28; --text: #ECE9F5; --muted: #9C97B0; --border: #2F2C38;
      --pick: #9DC4F5; --dock: #2A2833;
    }
  }
  :root[data-theme="dark"] {
    --bg: #17161C; --card: #211F28; --text: #ECE9F5; --muted: #9C97B0; --border: #2F2C38;
    --pick: #9DC4F5; --dock: #2A2833;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0; padding: 40px 16px 120px; background: var(--bg); color: var(--text);
    font: 15px/1.5 system-ui, -apple-system, "Segoe UI", sans-serif;
  }
  main { max-width: 1240px; margin: 0 auto; }
  h1 { font-size: 28px; margin: 0 0 4px; letter-spacing: -0.01em; }
  h2 { font-size: 21px; margin: 0; letter-spacing: -0.01em; }
  h3 { font-size: 15px; margin: 0; display: flex; align-items: center; gap: 8px; }
  .lead { color: var(--muted); margin: 0 0 20px; max-width: 760px; }
  .top { display: flex; flex-wrap: wrap; gap: 12px; align-items: center; justify-content: space-between; margin-bottom: 20px; }
  nav { display: flex; flex-wrap: wrap; gap: 6px; }
  nav a, .theme button {
    font: 13px system-ui, sans-serif; color: var(--text); text-decoration: none; background: var(--card);
    border: 1px solid var(--border); border-radius: 999px; padding: 5px 12px; cursor: pointer;
  }
  .theme { display: flex; gap: 6px; }
  .theme button[aria-pressed="true"] { border-color: var(--pick); color: var(--pick); }
  .legend { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 32px; }
  .pal {
    display: flex; align-items: center; gap: 6px; padding: 6px 12px 6px 6px; background: var(--card);
    border: 1px solid var(--border); border-radius: 999px; font-size: 13px;
  }
  .pal b { font-weight: 600; margin-right: 4px; }
  .pal i { width: 16px; height: 16px; border-radius: 50%; display: block; }
  .num {
    width: 22px; height: 22px; border-radius: 50%; display: grid; place-items: center;
    background: #1E1F22; color: #ECE9F5; font-size: 12px; font-weight: 600;
  }
  .card { background: var(--card); border: 1px solid var(--border); border-radius: 20px; padding: 20px; margin-bottom: 24px; }
  .family { display: grid; gap: 10px; }
  .fam { display: grid; grid-template-columns: 150px 1fr; align-items: center; gap: 12px; }
  .fam-label { font-size: 13px; color: var(--muted); }
  .dock {
    display: flex; flex-wrap: wrap; gap: 10px; padding: 10px 14px; background: var(--dock);
    border-radius: 18px; width: fit-content;
  }
  .dock figure { margin: 0; display: grid; justify-items: center; gap: 2px; }
  .dock img, .dock svg { width: 64px; height: 64px; display: block; }
  .dock figcaption { font: 11px ui-monospace, monospace; color: var(--muted); }
  section header { margin-bottom: 8px; }
  section header p { margin: 2px 0 0; color: var(--muted); font-size: 14px; }
  .row { display: grid; grid-template-columns: 250px 1fr; gap: 20px; padding: 18px 0; border-top: 1px solid var(--border); }
  .row:first-of-type { border-top: 0; }
  .meta p { margin: 4px 0 12px; color: var(--muted); font-size: 13px; }
  .letter {
    width: 24px; height: 24px; border-radius: 7px; background: #1E1F22; color: #ECE9F5;
    display: grid; place-items: center; font-size: 13px;
  }
  .sizes { display: flex; align-items: end; gap: 10px; }
  .sizes img { display: block; }
  .cells { display: grid; grid-template-columns: repeat(6, minmax(0, 1fr)); gap: 10px; }
  .cell {
    all: unset; cursor: pointer; display: grid; justify-items: center; gap: 4px; padding: 8px 4px 6px;
    border-radius: 14px; border: 2px solid transparent;
  }
  .cell:hover { background: var(--bg); }
  .cell:focus-visible { outline: 2px solid var(--pick); outline-offset: 2px; }
  .cell img { width: 100%; max-width: 128px; aspect-ratio: 1; display: block; }
  .cell span { font: 12px ui-monospace, monospace; color: var(--muted); }
  .cell.picked { border-color: var(--pick); }
  .cell.picked span { color: var(--pick); font-weight: 700; }
  .bar {
    position: fixed; left: 16px; right: 16px; bottom: 16px; max-width: 1240px; margin: 0 auto;
    background: var(--card); border: 1px solid var(--border); border-radius: 16px; padding: 10px 14px;
    display: flex; gap: 12px; align-items: center; box-shadow: 0 8px 30px rgba(0,0,0,.18);
  }
  .bar output { flex: 1; font: 13px ui-monospace, monospace; color: var(--muted); overflow-wrap: anywhere; }
  .bar button {
    font: 13px system-ui, sans-serif; border: 1px solid var(--border); background: var(--bg); color: var(--text);
    border-radius: 10px; padding: 6px 12px; cursor: pointer; white-space: nowrap;
  }
  @media (max-width: 860px) {
    .row { grid-template-columns: 1fr; gap: 10px; }
    .cells { grid-template-columns: repeat(3, minmax(0, 1fr)); }
    .fam { grid-template-columns: 1fr; gap: 4px; }
    .dock img, .dock svg { width: 44px; height: 44px; }
  }
</style>
</head>
<body>
<main>
  <h1>Enigma app icons</h1>
  <p class="lead">{{COUNT}} variants for {{APPCOUNT}} applications, each on the Enigma.GitClient tile (#1E1F22, a 240-unit square
  rounded by 48). A variant is named by application, shape letter and palette number: <code>MSI-A1</code> is the
  first Msi shape in the Classic palette. Click variants to pick them, then copy the list into your feedback.</p>

  <div class="top">
    <nav>{{NAV}}</nav>
    <div class="theme" role="group" aria-label="Page background">
      <button data-theme="light">Light desktop</button><button data-theme="dark">Dark desktop</button>
    </div>
  </div>

  <div class="legend">{{LEGEND}}</div>

  <div class="card">
    <h2>Family</h2>
    <p class="lead" style="margin:2px 0 14px">One shape of every application, one palette per row: GC-A1 is the current GitClient icon.</p>
    <div class="family">{{FAMILY}}</div>
  </div>

  {{SECTIONS}}
</main>

<div class="bar">
  <output id="picks">Nothing picked yet: click a variant.</output>
  <button id="copy">Copy</button><button id="clear">Clear</button>
</div>

<script>
  const KEY = "enigma-app-icons-picks";
  const load = () => { try { return JSON.parse(localStorage.getItem(KEY)) || []; } catch { return []; } };
  const save = v => { try { localStorage.setItem(KEY, JSON.stringify(v)); } catch {} };
  let picks = load();
  const out = document.getElementById("picks");

  function render() {
    document.querySelectorAll(".cell").forEach(c => c.classList.toggle("picked", picks.includes(c.dataset.id)));
    out.textContent = picks.length ? "Picked: " + picks.join(", ") : "Nothing picked yet: click a variant.";
  }
  document.querySelectorAll(".cell").forEach(c => c.addEventListener("click", () => {
    const id = c.dataset.id;
    picks = picks.includes(id) ? picks.filter(p => p !== id) : [...picks, id];
    save(picks); render();
  }));
  document.getElementById("clear").addEventListener("click", () => { picks = []; save(picks); render(); });
  document.getElementById("copy").addEventListener("click", async () => {
    const text = picks.join(", ");
    try { await navigator.clipboard.writeText(text); } catch { prompt("Copy the picks:", text); }
  });

  const root = document.documentElement;
  const buttons = document.querySelectorAll(".theme button");
  function setTheme(t) {
    if (t) root.dataset.theme = t; else delete root.dataset.theme;
    buttons.forEach(b => b.setAttribute("aria-pressed", String(b.dataset.theme === t)));
    try { t ? localStorage.setItem(KEY + "-theme", t) : localStorage.removeItem(KEY + "-theme"); } catch {}
  }
  buttons.forEach(b => b.addEventListener("click", () => setTheme(root.dataset.theme === b.dataset.theme ? null : b.dataset.theme)));
  let saved = null; try { saved = localStorage.getItem(KEY + "-theme"); } catch {}
  setTheme(saved);
  render();
</script>
</body>
</html>
"""


if __name__ == "__main__":
    count = len(write_icons())
    write_preview()
    print(f"{count} icons and preview.html written to {ROOT}")
