"""Composite the meaning onto the photoreal plates: red grease-pencil loops, drawn in code, around
the frames a reviewer would send to a person (the one under the loupe and two more). Coordinates
are fractions of the plate (x right, y down), read off each plate by eye; tilt follows the strips.

    python analysis/cover_ai_composite.py      # docs/figures/cover_ai/cover-<variant>.png, covers_ai.png
"""
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

import plotkit as pk

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AI = os.path.join(ROOT, "docs", "figures", "cover_ai")
TITLE = "A Second Pair of Eyes for Egocentric Labels: Gemini Decision 2 on NVIDIA Human-1M"
PENCIL = "#d8302a"

# plate file, tilt (deg, counterclockwise), loops: (x, y, half-width, half-height) as fractions
PLATES = {
    "slides": ("plate-slides-1.png", 15, [(0.669, 0.489, 0.105, 0.17), (0.17, 0.46, 0.065, 0.085), (0.86, 0.86, 0.065, 0.085)]),
    "negatives": ("plate-negatives-2.png", 15, [(0.575, 0.478, 0.105, 0.17), (0.2, 0.25, 0.06, 0.08), (0.8, 0.74, 0.06, 0.08)]),
    "warm": ("plate-warm-3.png", 20, [(0.669, 0.489, 0.10, 0.165), (0.335, 0.375, 0.075, 0.1), (0.83, 0.675, 0.075, 0.1)]),
}


def loop(ax, cx, cy, rx, ry, tilt, seed, lw):
    rng = np.random.default_rng(seed)
    t = np.linspace(0, 2 * np.pi * 1.12, 160) + rng.random() * 6
    wob = 1 + 0.045 * np.sin(3 * t + rng.random() * 6) + 0.025 * np.sin(7 * t)
    x, y = rx * wob * np.cos(t), ry * wob * np.sin(t)
    a = np.deg2rad(tilt)
    xs, ys = cx + x * np.cos(a) - y * np.sin(a), cy + x * np.sin(a) + y * np.cos(a)
    ax.plot(xs, ys, color=PENCIL, lw=lw, alpha=0.9, solid_capstyle="round", solid_joinstyle="round")


def compose(name):
    f, tilt, loops = PLATES[name]
    img = np.asarray(Image.open(os.path.join(AI, f)).convert("RGB"))
    fig = plt.figure(figsize=(16, 9), dpi=100)
    ax = fig.add_axes((0, 0, 1, 1))
    ax.imshow(img, extent=(0, 160, 0, 90), aspect="auto")
    ax.set_xlim(0, 160); ax.set_ylim(0, 90); ax.axis("off")
    for i, (x, y, w, h) in enumerate(loops):
        loop(ax, x * 160, (1 - y) * 90, w * 160, h * 90, tilt, 7 + i, 8.5 if i == 0 else 7)
    out = os.path.join(AI, f"cover-{name}.png")
    fig.savefig(out, dpi=100)
    plt.close(fig)
    return out


if __name__ == "__main__":
    paths = [compose(n) for n in PLATES]
    print(pk.contact_sheet(paths, os.path.join(ROOT, "docs", "figures", "covers_ai.png"), title=TITLE))
