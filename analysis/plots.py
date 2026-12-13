"""The post's figures, drawn with plotkit from the label-review records and results/lr_*.tsv.

    uv run python analysis/plots.py      # docs/figures/<name>.png and <name>-dark.png

1. bar_sweep: share of true and corrupted labels flagged as the bar moves (E1, d2:high, whole).
2. catch_by_type: catch rate per error type with the clip and from the label text alone (E1, E2b).
"""
import csv
import os
import sys

import numpy as np

import plotkit as pk

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import labels as L  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, "docs", "figures")
# LABEL_RUN picks the run folder (a fresh rerun's tag); default: the committed run.
RAW = os.path.join(ROOT, "results", "raw", os.environ.get("LABEL_RUN", "label-2026-12-13"))
TYPE_NAMES = {"hand": "Wrong hand", "action": "Wrong verb", "object": "Wrong object", "absent": "Not in the clip"}


def pct(v):
    """Percent rounded half up (0.645 -> 65%), as the post writes it."""
    return f"{int(v * 100 + 0.5 + 1e-9)}%"


def tsv(name):
    with open(os.path.join(ROOT, "results", f"{name}.tsv")) as f:
        return list(csv.DictReader(f, delimiter="\t"))


def _main_matrix():
    segs, X = L.matrix(L.main_arm(L.load([RAW])))
    return X


def _sweep():
    X = _main_matrix()
    ts = np.round(np.arange(0.50, 0.991, 0.01), 2)
    true = [(X[:, 0] > t).mean() for t in ts]
    bad = [(X[:, 1:] > t).mean() for t in ts]
    bar = float(np.quantile(X[:, 0], L.PASS))
    return ts, true, bad, bar


def bar_sweep(size="blog"):
    t = pk.current()
    ts, true, bad, bar = _sweep()
    fig, ax = pk.figure(size, title="At 0.5 it doubts four in ten correct labels",
                        subtitle="Share of labels flagged as the bar on P(\"not fully correct\") rises, "
                                 "200 Human-1M segments, Gemini Decision 2",
                        note="Source: 200 Human-1M segments, five labels each (companion repo)")  # fmt: skip
    pk.style_axes(ax, "Labels flagged", "Bar on P(\"not fully correct\")", yfmt="{:.0%}", xfmt="{:.2f}")
    ax.set_xlim(0.49, 1.0)
    ax.set_ylim(0, 1.0)
    ax.plot(ts, bad, color=t.blue, lw=pk.fs(2), solid_capstyle="round", zorder=4)
    ax.plot(ts, true, color=t.gray, lw=pk.fs(2), solid_capstyle="round", zorder=3)
    ax.axvline(0.5, color=t.axis, lw=pk.fs(1), zorder=2)
    ax.axvline(bar, color=t.ink2, lw=pk.fs(1), ls=(0, (4, 3)), zorder=2)
    i5 = 0
    ib = int(np.argmin(np.abs(ts - bar)))
    for x, y, c in ((ts[i5], bad[i5], t.blue), (ts[i5], true[i5], t.gray), (bar, bad[ib], t.blue), (bar, true[ib], t.gray)):
        pk.dot(ax, x, y, c)
    pk.value_label(ax, f"{pct(bad[i5])} of wrong labels", (ts[i5], bad[i5]), 10, 14, ha="left", va="center")
    pk.value_label(ax, f"{pct(true[i5])} of correct labels", (ts[i5], true[i5]), 10, 14, ha="left", va="center")
    pk.value_label(ax, "bar where 9 in 10\ncorrect labels pass", (bar, 0.97), -6, 0, ha="right", va="top", color=t.ink2)
    pk.value_label(ax, f"{pct(bad[ib])}", (bar, bad[ib]), 10, 2, ha="left", va="center")
    pk.value_label(ax, f"{pct(true[ib])}", (bar, true[ib]), 10, 2, ha="left", va="center")
    pk.legend(ax, [("Wrong labels (four kinds of corruption)", t.blue), ("Correct labels", t.gray)],
              kind="line", loc="lower left", bbox_to_anchor=(0.03, 0.02))  # fmt: skip
    return fig


def alt_bar_sweep():
    ts, true, bad, bar = _sweep()
    ib = int(np.argmin(np.abs(ts - bar)))
    return (f"Two falling curves. At a bar of 0.5 the reviewer flags {pct(bad[0])} of wrong labels but also "
            f"{pct(true[0])} of correct ones. At {bar:.2f}, where 9 in 10 correct labels pass, it still flags "
            f"{pct(bad[ib])} of wrong labels.")


def _types():
    rows = {r["arm"].split(",")[0].split()[0]: r for r in tsv("lr_headline")}
    video = [float(rows["E1"][f"catch {k}"]) for k in L.TYPES]
    text = [float(rows["E2b"][f"catch {k}"]) for k in L.TYPES]
    order = np.argsort(video)[::-1]
    return [L.TYPES[i] for i in order], [video[i] for i in order], [text[i] for i in order]


def catch_by_type(size="blog"):
    t = pk.current()
    types, video, text = _types()
    fig, ax = pk.figure(size, title="Missing actions need the clip; wrong verbs barely do",
                        subtitle="Share of wrong labels flagged at the bar where 9 in 10 correct labels pass, "
                                 "200 segments per kind, Gemini Decision 2",
                        note="Source: 200 Human-1M segments, five labels each (companion repo)")  # fmt: skip
    pk.style_axes(ax, "Wrong labels flagged", yfmt="{:.0%}")
    pk.category_axis(ax, [TYPE_NAMES[k] for k in types])
    ax.set_ylim(0, 0.85)
    w, gap = pk.bar_width(ax, 22), pk.bar_width(ax, 2)
    for j, (vals, color) in enumerate(((video, t.blue), (text, t.gray))):
        off = (j - 0.5) * (w + gap)
        for i, v in enumerate(vals):
            pk.bar(ax, i + off, v, w, color)
            pk.value_label(ax, f"{pct(v)}", (i + off, v), color=t.ink if j == 0 else t.ink2)
    pk.legend(ax, [("With the clip", t.blue), ("Label text only, no clip", t.gray)], loc="upper right")
    return fig


def alt_catch_by_type():
    types, video, text = _types()
    parts = ", ".join(f"{TYPE_NAMES[k].lower()} {pct(v)} with the clip vs {pct(x)} from the text alone"
                      for k, v, x in zip(types, video, text))
    return f"Grouped bars of the share of wrong labels flagged: {parts}."


if __name__ == "__main__":
    for fn, name, alt in ((bar_sweep, "bar_sweep", alt_bar_sweep), (catch_by_type, "catch_by_type", alt_catch_by_type)):
        r = pk.render_both(fn, name, FIG, alt=alt())
        print(name, "|", alt())
