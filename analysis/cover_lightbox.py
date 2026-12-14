"""Lightbox cover sketches (owner picked the lightbox idea, 2026-12-14): first-person film frames on a
glowing light table, a grease pencil circling the few frames worth a second look, and a loupe.
Code-drawn sketches; a photoreal version is made from the chosen one only if the owner asks.

    uv run python analysis/cover_lightbox.py   # docs/figures/cover_lb_<name>.png and covers_lightbox.png
"""
import os

import numpy as np
from matplotlib.patches import Circle, Ellipse, FancyBboxPatch, Polygon, Rectangle
from matplotlib.transforms import Affine2D

import plotkit as pk

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, "docs", "figures")
TITLE = "A Second Pair of Eyes for Egocentric Labels: Gemini Decision 2 on NVIDIA Human-1M"

DESK = "#1d1a17"          # dark walnut desk
GLOW = "#fff6e2"          # light table surface, warm white
GLOW_EDGE = "#e9dcc0"
FILM = "#2a211b"          # film base, brown-black
PENCIL = "#d8342a"        # red grease pencil
TABLES = ["#b9a58a", "#a7b3a0", "#c2b2a0", "#9fb0b8", "#b8a7a7", "#aab79c"]
OBJS = ["#e46b3c", "#3f78c0", "#f1c84b", "#6aa36f", "#c4553f", "#8a6bbd"]
SKIN = "#d9a988"
SLEEVES = ["#3c8f8a", "#5b6fb0", "#b0574a", "#4f7d4f", "#7a6a5a", "#3d6f9c"]


def rbox(ax, x, y, w, h, fc, ec="none", lw=0, r=1.0, z=3, tr=None):
    p = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", facecolor=fc, edgecolor=ec,
                       lw=lw, zorder=z)  # fmt: skip
    if tr is not None:
        p.set_transform(tr)
    ax.add_patch(p)
    return p


def scene(ax, x, y, w, h, k, z=4, tr=None, clip=None):
    """One first-person frame: a work surface, an object and two forearms from the bottom edge."""
    rng = np.random.default_rng(k)
    pats = [Rectangle((x, y), w, h, facecolor=TABLES[k % 6], lw=0, zorder=z)]
    ox, oy = x + w * (0.42 + 0.16 * rng.random()), y + h * (0.5 + 0.12 * rng.random())
    ow, oh = w * (0.22 + 0.1 * rng.random()), h * (0.16 + 0.1 * rng.random())
    pats.append(Rectangle((ox - ow / 2, oy - oh / 2), ow, oh, facecolor=OBJS[k % 6], lw=0, zorder=z + 0.1))
    for sx in (-1, 1):
        reach = 0.12 if (k + (sx > 0)) % 3 else 0.3
        hx, hy = ox + sx * w * reach, oy - h * 0.12
        bx = x + w * (0.5 + sx * 0.32)
        pats.append(Polygon([(bx - 0.1 * w, y), (bx + 0.1 * w, y), (hx + 0.06 * w, hy - 0.05 * h),
                             (hx - 0.06 * w, hy - 0.05 * h)], closed=True, facecolor=SLEEVES[k % 6], lw=0, zorder=z + 0.2))  # fmt: skip
        pats.append(Ellipse((hx, hy + 0.03 * h), 0.13 * w, 0.2 * h, facecolor=SKIN, lw=0, zorder=z + 0.3))
    for p in pats:
        if tr is not None:
            p.set_transform(tr)
        ax.add_patch(p)
        if clip is not None:
            p.set_clip_path(clip)


def strip(ax, x, y, n, fw, fh, k0, tr=None, z=3):
    """A strip of film: brown base, sprocket holes top and bottom, n frames. Returns frame boxes."""
    gap, pad = 1.2, 3.2
    W = n * fw + (n + 1) * gap
    base = Rectangle((x, y), W, fh + 2 * pad, facecolor=FILM, lw=0, zorder=z)
    if tr is not None:
        base.set_transform(tr)
    ax.add_patch(base)
    for i in range(int(W / 2.6)):
        for yy in (y + 0.9, y + fh + 2 * pad - 2.3):
            r = Rectangle((x + 0.8 + i * 2.6, yy), 1.3, 1.4, facecolor=GLOW, lw=0, zorder=z + 0.1)
            if tr is not None:
                r.set_transform(tr)
            ax.add_patch(r)
    boxes = []
    for i in range(n):
        fx = x + gap + i * (fw + gap)
        scene(ax, fx, y + pad, fw, fh, k0 + i, z=z + 0.5, tr=tr)
        boxes.append((fx, y + pad, fw, fh))
    return boxes


def grease_circle(ax, cx, cy, rx, ry, seed, tr=None, z=8, lw=4.0):
    """A hand-drawn loop: a bit more than one turn, wobbling radius, open end."""
    rng = np.random.default_rng(seed)
    t = np.linspace(0, 2 * np.pi * 1.12, 140) + rng.random()
    wob = 1 + 0.05 * np.sin(3 * t + rng.random() * 6) + 0.03 * np.sin(7 * t)
    xs, ys = cx + rx * wob * np.cos(t), cy + ry * wob * np.sin(t)
    (ln,) = ax.plot(xs, ys, color=PENCIL, lw=lw, solid_capstyle="round", alpha=0.92, zorder=z)
    if tr is not None:
        ln.set_transform(tr)


def loupe(ax, cx, cy, r, k, src, z=10):
    """A loupe resting on the table: a dark ring, a soft shadow, and the frame under it magnified."""
    ax.add_patch(Circle((cx + 1.4, cy - 1.8), r + 2.6, facecolor="#000000", alpha=0.25, lw=0, zorder=z - 1))
    lens = Circle((cx, cy), r, facecolor=GLOW, lw=0, zorder=z)
    ax.add_patch(lens)
    sx, sy, sw, sh = src
    m = 2.2
    scene(ax, cx - sw * m / 2, cy - sh * m / 2, sw * m, sh * m, k, z=z + 0.1, clip=lens)
    ax.add_patch(Circle((cx, cy), r, facecolor="none", edgecolor="#2b2b2e", lw=9, zorder=z + 1))
    ax.add_patch(Circle((cx, cy), r - 0.9, facecolor="none", edgecolor="#6b6b70", lw=1.5, zorder=z + 1.1))
    ax.add_patch(Circle((cx - r * 0.35, cy + r * 0.4), r * 0.22, facecolor="white", alpha=0.18, lw=0, zorder=z + 1.2))


def table(ax, x, y, w, h):
    ax.add_patch(Rectangle((x - 2.2, y - 2.2), w + 4.4, h + 4.4, facecolor="#3a332c", lw=0, zorder=1))
    for i, a in enumerate((0.10, 0.07, 0.04)):
        e = 3 + i * 3
        ax.add_patch(Rectangle((x - e, y - e), w + 2 * e, h + 2 * e, facecolor=GLOW, alpha=a, lw=0, zorder=1.5))
    rbox(ax, x, y, w, h, GLOW, ec=GLOW_EDGE, lw=1.2, r=0.6, z=2)


def message(ax, x, y, text, color="#f3ede2", size=19):
    ax.text(x, y, text, color=color, fontsize=size, weight="bold", ha="left", va="center", zorder=20,
            fontfamily=pk.SANS if hasattr(pk, "SANS") else None)  # fmt: skip


def candidate_strips():
    """Two strips on the table; two frames circled in grease pencil, the loupe on one of them."""
    fig = pk.new_figure((16, 9)) if False else None
    fig, ax, _ = pk.cover_canvas("night")
    fig.patch.set_facecolor(DESK)
    ax.set_facecolor(DESK)
    table(ax, 8, 14, 144, 66)
    b1 = strip(ax, 6, 50, 6, 19, 13, 0)
    b2 = strip(ax, 20, 22, 6, 19, 13, 6)
    for (x, y, w, h), sd in ((b1[1], 3), (b2[4], 5)):
        grease_circle(ax, x + w / 2, y + h / 2, w * 0.66, h * 0.82, sd)
    x, y, w, h = b2[4]
    loupe(ax, x + w / 2 + 1, y + h / 2 + 9, 13, 10, (x, y, w, h))
    ax.set_ylim(2, 92)  # center the table vertically (no text band)

    return fig


def candidate_diagonal():
    """One long strip crossing the table on a slant, three loops, the loupe on the middle loop."""
    fig, ax, _ = pk.cover_canvas("night")
    fig.patch.set_facecolor(DESK)
    ax.set_facecolor(DESK)
    table(ax, 8, 16, 144, 68)
    tr = Affine2D().rotate_deg_around(80, 50, 12) + ax.transData
    b = strip(ax, 4, 42, 8, 17, 12, 20, tr=tr)
    for i, sd in ((1, 7), (4, 8), (6, 9)):
        x, y, w, h = b[i]
        grease_circle(ax, x + w / 2, y + h / 2, w * 0.68, h * 0.84, sd, tr=tr)
    x, y, w, h = b[4]
    p = tr.transform((x + w / 2, y + h / 2))
    cx, cy = ax.transData.inverted().transform(p)
    loupe(ax, cx + 4, cy + 13, 12, 24, (x, y, w, h))
    ax.set_ylim(5, 95)

    return fig


def candidate_contact():
    """A contact sheet of many frames; a few loops, one loupe on a frame nobody circled."""
    fig, ax, _ = pk.cover_canvas("night")
    fig.patch.set_facecolor(DESK)
    ax.set_facecolor(DESK)
    table(ax, 8, 8, 106, 74)
    boxes = []
    for r in range(4):
        boxes += strip(ax, 10, 10 + r * 18, 5, 18, 12, 40 + r * 5)
    for i, sd in ((2, 11), (8, 12), (17, 13)):
        x, y, w, h = boxes[i]
        grease_circle(ax, x + w / 2, y + h / 2, w * 0.64, h * 0.8, sd, lw=3.4)
    x, y, w, h = boxes[11]
    loupe(ax, x + w / 2 + 2, y + h / 2 + 2, 12.5, 51, (x, y, w, h))
    ax.set_xlim(-19, 141)  # center the sheet horizontally (no text column)


    return fig


def full_canvas():
    fig, ax, _ = pk.cover_canvas("night")
    fig.patch.set_facecolor(GLOW)
    ax.set_facecolor(GLOW)  # backlight shows only in the gaps between strips
    return fig, ax


def rows(ax, n_rows, fw, fh, y0, x0, k0, tr=None, step=None):
    """Strips stacked edge to edge past the frame, so the film fills the whole cover."""
    pad = 3.2
    step = step or fh + 2 * pad + 0.8
    out = []
    for r in range(n_rows):
        out.append(strip(ax, x0 - (r % 2) * fw * 0.45, y0 + r * step, 14, fw, fh, k0 + r * 14, tr=tr))
    return out


def candidate_bleed():
    """Four strips fill the frame edge to edge; two loops and a loupe."""
    fig, ax = full_canvas()
    R = rows(ax, 5, 21, 14, -6, -8, 0)
    for (r, i), sd in (((1, 3), 3), ((3, 5), 5)):
        x, y, w, h = R[r][i]
        grease_circle(ax, x + w / 2, y + h / 2, w * 0.64, h * 0.8, sd, lw=4.5)
    x, y, w, h = R[3][5]
    loupe(ax, x + w / 2 + 14, y + h / 2 - 9, 14, 3 * 14 + 5, (x, y, w, h))
    return fig


def candidate_tilt():
    """The same wall of film, tilted, bleeding off every edge."""
    fig, ax = full_canvas()
    tr = Affine2D().rotate_deg_around(80, 45, -9) + ax.transData
    R = rows(ax, 7, 20, 13, -30, -30, 30, tr=tr)
    for (r, i), sd in (((2, 5), 7), ((4, 7), 8), ((3, 3), 9)):
        x, y, w, h = R[r][i]
        grease_circle(ax, x + w / 2, y + h / 2, w * 0.64, h * 0.8, sd, tr=tr, lw=4.5)
    x, y, w, h = R[4][7]
    cx, cy = ax.transData.inverted().transform(tr.transform((x + w / 2, y + h / 2)))
    loupe(ax, cx + 12, cy + 10, 13, 30 + 4 * 14 + 7, (x, y, w, h))
    return fig


def candidate_macro():
    """Close up: two strips of big frames fill the cover; one loop, the loupe on it."""
    fig, ax = full_canvas()
    R = rows(ax, 3, 36, 24, -7, -14, 60, step=33)
    x, y, w, h = R[1][2]
    grease_circle(ax, x + w / 2, y + h / 2, w * 0.62, h * 0.78, 11, lw=6)
    loupe(ax, x + w / 2 + 20, y + h / 2 + 14, 15, 60 + 14 + 2, (x, y, w, h))
    return fig


CANDIDATES = {"bleed": candidate_bleed, "tilt": candidate_tilt, "macro": candidate_macro}

if __name__ == "__main__":
    paths = []
    for name, fn in CANDIDATES.items():
        with pk.theme("light"):
            paths.append(pk.save_cover(fn(), os.path.join(FIG, f"cover_fb_{name}.png")))
    print(pk.contact_sheet(paths, os.path.join(FIG, "covers_fullbleed.png"), title=TITLE))
