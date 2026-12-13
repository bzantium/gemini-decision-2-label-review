"""The post's cover: three candidates (one 1600 x 900 PNG each) and a contact sheet. No title on the
cover (it is printed next to it); one message line with what the title doesn't say. Candidate B
draws real Decision 2 scores (E1), so its proportions are measured ones.

    uv run python analysis/cover.py      # docs/figures/cover_<name>.png and docs/figures/covers.png
"""
import os
import sys

import numpy as np
from matplotlib.patches import Ellipse, FancyBboxPatch, Polygon, Rectangle

import plotkit as pk

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import labels as L  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, "docs", "figures")
# LABEL_RUN picks the run folder (a fresh rerun's tag); default: the committed run.
RAW = os.path.join(ROOT, "results", "raw", os.environ.get("LABEL_RUN", "label-2026-12-13"))
TITLE = "A Second Pair of Eyes for Egocentric Labels: Gemini Decision 2 on NVIDIA Human-1M"


def rbox(ax, x, y, w, h, fc, ec="none", lw=0, r=1.2, z=3):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
                                facecolor=fc, edgecolor=ec, lw=lw, zorder=z))  # fmt: skip


def frame(ax, s, x, y, w, h, hands="both", obj=None, z=3, hand_color=None):
    """A first-person frame: a table seen from above, the object, and the arms coming in from the
    bottom edge. hands: 'both', 'left' or 'right' (which hands touch the object)."""
    rbox(ax, x, y, w, h, pk.shade(s.bg, -0.35) if s.name != "ink" else "#1b1c22", r=0.8, z=z)
    ax.add_patch(Polygon([(x + 0.06 * w, y + 0.62 * h), (x + 0.94 * w, y + 0.62 * h), (x + w, y + 0.2 * h),
                          (x, y + 0.2 * h)], closed=True, facecolor=pk.shade(s.line, 0.12), lw=0, zorder=z + 0.1))  # fmt: skip
    ox, oy = x + 0.5 * w, y + 0.45 * h
    ax.add_patch(Rectangle((ox - 0.17 * w, oy - 0.06 * h), 0.34 * w, 0.14 * h,
                           facecolor=obj or s.ink2, lw=0, zorder=z + 0.2))  # fmt: skip
    hc = hand_color or pk.shade(s.ink, -0.12)
    for side in ("left", "right"):
        sx = -1 if side == "left" else 1
        on = hands == "both" or hands == side
        hx = ox + sx * (0.15 if on else 0.36) * w
        hy = oy + (0.02 if on else -0.2) * h
        bx = x + (0.5 + sx * 0.3) * w
        ax.add_patch(Polygon([(bx - 0.075 * w, y), (bx + 0.075 * w, y), (hx + 0.045 * w, hy - 0.05 * h),
                              (hx - 0.045 * w, hy - 0.05 * h)], closed=True, facecolor=hc, lw=0, zorder=z + 0.3))  # fmt: skip
        ax.add_patch(Ellipse((hx, hy + 0.02 * h), 0.13 * w, 0.2 * h, facecolor=hc, lw=0, zorder=z + 0.4))
        ax.add_patch(Ellipse((hx - sx * 0.065 * w, hy - 0.02 * h), 0.05 * w, 0.1 * h, angle=sx * 35,
                             facecolor=hc, lw=0, zorder=z + 0.4))  # thumb, toward the middle


def tick(ax, x, y, size, color, lw=2.2, z=6):
    ax.plot([x - size * 0.5, x - size * 0.1, x + size * 0.6], [y, y - size * 0.45, y + size * 0.5],
            color=color, lw=lw, solid_capstyle="round", solid_joinstyle="round", zorder=z)  # fmt: skip


def candidate_checklist():
    """A checklist beside a strip of first-person frames: most rows get a quiet tick, two get a
    question mark with a leader to the frame where label and picture disagree."""
    fig, ax, s = pk.cover_canvas("indigo", glow=(110, 50))
    # clipboard
    cx, cy, cw, ch = 12, 8, 54, 74
    rbox(ax, cx, cy, cw, ch, pk.shade(s.bg, 0.86), r=2.5, z=2)
    rbox(ax, cx + cw / 2 - 9, cy + ch - 3, 18, 6, pk.shade(s.bg, -0.35), r=1.5, z=3)
    rows, flagged = 11, {3: 1, 8: 4}  # row -> frame index it points to
    ink_dark = pk.shade(s.bg, -0.55)
    for i in range(rows):
        ry = cy + ch - 11 - i * 5.9
        rbox(ax, cx + 4, ry - 1.7, 3.4, 3.4, "none", ec=pk.shade(s.bg, 0.2), lw=1.2, r=0.6, z=4)
        lw_ = 30 - 7 * ((i * 7) % 4) / 3
        ax.plot([cx + 11, cx + 11 + lw_], [ry, ry], color=pk.shade(s.bg, 0.55), lw=4, solid_capstyle="round", zorder=4)
        if i in flagged:
            ax.text(cx + 5.7, ry - 0.1, "?", fontsize=30, weight="bold", color=s.accent, ha="center", va="center",
                    fontfamily="DejaVu Sans", zorder=6)  # fmt: skip
        else:
            tick(ax, cx + 5.8, ry + 0.3, 3.0, ink_dark, lw=2.0)
    # film strip of frames, top right
    fx0, fy, fw, fh, gap = 76, 44, 16.5, 15, 1.6
    strip_w = 4 * fw + 3 * gap + 4
    rbox(ax, fx0 - 2, fy - 4, strip_w, fh * 2 + gap + 8, pk.shade(s.bg, -0.45), r=1.2, z=2)
    hands = ["both", "right", "both", "left", "both", "right", "both", "left"]
    pos = []
    for k in range(8):
        r_, c_ = divmod(k, 4)
        x = fx0 + c_ * (fw + gap)
        y = fy + (1 - r_) * (fh + gap)
        frame(ax, s, x, y, fw, fh, hands[k], obj=pk.shade(s.ink2, -0.1))
        pos.append((x, y))
    for row, k in flagged.items():
        x, y = pos[k]
        rbox(ax, x - 0.6, y - 0.6, fw + 1.2, fh + 1.2, "none", ec=s.accent, lw=2.4, r=1.0, z=5)
        ry = cy + ch - 11 - row * 5.9
        ax.plot([cx + 9, cx + cw + 4, x + fw / 2], [ry, ry, y - 0.6 if y < fy + 1 else y - 0.6],
                color=s.accent, lw=1.6, ls=(0, (3, 2.5)), zorder=5)
    pk.cover_message(ax, s, 76, 22, "it ticks the easy ones;\nyou check the question marks", size=19)
    return fig


def _sample_scores(n_true=36, n_bad=12, seed=2):
    """A random sample of real E1 scores: true labels and corrupted ones, plus the 90%-pass bar.
    Seed 2 puts 6 of 12 wrong labels and 4 of 36 true ones past the bar, close to the measured
    54% and 10.5% (review D4-5: seed 3 showed 8 of 12)."""
    segs, X = L.matrix(L.main_arm(L.load([RAW])))
    bar = float(np.quantile(X[:, 0], L.PASS))
    rng = np.random.default_rng(seed)
    t = rng.choice(X[:, 0], n_true, replace=False)
    b = rng.choice(X[:, 1:].ravel(), n_bad, replace=False)
    pts = [(v, False) for v in t] + [(v, True) for v in b]
    pts.sort(key=lambda p: p[0])
    return pts, bar


def candidate_sorted():
    """Label cards lined up by how much the reviewer doubts them (real E1 scores, a random 48);
    the ones past the bar where 9 in 10 correct labels pass are lifted into a person's tray."""
    fig, ax, s = pk.cover_canvas("blueprint", glow=(90, 45))
    pk.cover_grid(ax, s, step=5, major=4)
    pts, bar = _sample_scores()
    n = len(pts)
    x0, x1, base = 10, 150, 18
    step = (x1 - x0) / n
    cut = sum(1 for v, _ in pts if v <= bar)
    tray_y = 52
    for i, (v, bad) in enumerate(pts):
        up = i >= cut
        h = 4 + 24 * v
        x = x0 + i * step
        y = tray_y + 4 if up else base
        col = s.accent2 if bad else s.ink2  # teal: the last cover (20261209) used the peach accent
        rbox(ax, x + 0.35, y, step - 0.7, h, col if bad else "none", ec=col, lw=1.1, r=0.5, z=4)
    # the bar and the tray
    bx = x0 + cut * step - 0.2
    ax.plot([bx, bx], [base - 4, 86], color=s.ink, lw=1.2, ls=(0, (4, 3)), zorder=3)
    tx = x0 + cut * step - 1.5
    rbox(ax, tx, tray_y, x1 - tx + 1.5, 3, s.ink, r=0.6, z=3)
    pk.cover_label(ax, s, tx + 3, tray_y - 3.5, "to a person", size=11, color=s.ink, ha="left")
    pk.cover_label(ax, s, x0, base - 5, "passes", size=11, color=s.ink2, ha="left")
    pk.cover_message(ax, s, 10, 74, "the doubtful ones go to a person;\nsome wrong ones still pass", size=20)
    return fig


def candidate_zoom():
    """A long strip of labeled frames with one stretch magnified: the wrong hand gets a question
    mark, the wrong verb slips through with a tick."""
    fig, ax, s = pk.cover_canvas("ink")
    n, x0, y0, c = 40, 8, 10, 3.6
    lo, hi = 22, 24
    for i in range(n):
        ax.add_patch(Rectangle((x0 + i * c + 0.3, y0), c - 0.6, 3.4, color=s.line if not lo <= i < hi else s.ink2, lw=0, zorder=3))
        ax.add_patch(Rectangle((x0 + i * c + 0.3, y0 - 2.2), c - 0.6, 1.2, color=pk.shade(s.line, 0.1), lw=0, zorder=3))
    ax.add_patch(Rectangle((x0 + lo * c - 0.4, y0 - 3.2), (hi - lo) * c + 0.8, 7.8, facecolor="none",
                           edgecolor=s.ink, lw=1, zorder=4))  # fmt: skip
    bw, bh, by = 50, 38, 34
    bxs = (22, 88)
    for xa, xb in ((x0 + lo * c - 0.4, bxs[0]), (x0 + hi * c + 0.4, bxs[1] + bw)):
        ax.plot([xa, xb], [y0 + 4.6, by - 1], color=s.ink2, lw=0.8, ls=(0, (2, 2)), zorder=3)
    labels = [("smoothen shirt", "with left hand", True), ("pull shirt", "with both hands", False)]
    for bx, (verb, hand, flagged) in zip(bxs, labels):
        frame(ax, s, bx, by + 12, bw, bh - 12, "both", obj="#e9e9ee", hand_color="#c9a58a")
        tag_y = by
        rbox(ax, bx, tag_y - 4, bw, 14, "#1b1c22", ec=s.accent if flagged else s.line, lw=1.8 if flagged else 1, r=0.8, z=4)
        pk.cover_label(ax, s, bx + 3, tag_y + 6.3, verb, size=14, color=s.ink)
        pk.cover_label(ax, s, bx + 3, tag_y - 0.3, hand, size=14, color=s.ink)
        if flagged:
            ax.text(bx + bw - 5, tag_y + 3, "?", fontsize=40, weight="bold", color=s.accent, ha="center", va="center",
                    fontfamily="DejaVu Sans", zorder=7)  # fmt: skip
        else:
            tick(ax, bx + bw - 5, tag_y + 3, 5, s.ink2, lw=3.2, z=7)
    pk.cover_message(ax, s, 10, 82, "sees the wrong hand, misses the wrong verb", size=19)
    return fig


CANDIDATES = {"checklist": candidate_checklist, "sorted": candidate_sorted, "zoom": candidate_zoom}

if __name__ == "__main__":
    paths = []
    for name, fn in CANDIDATES.items():
        with pk.theme("light"):
            paths.append(pk.save_cover(fn(), os.path.join(FIG, f"cover_{name}.png")))
    print(pk.contact_sheet(paths, os.path.join(FIG, "covers.png"), title=TITLE))
