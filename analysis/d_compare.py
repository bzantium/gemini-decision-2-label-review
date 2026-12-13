"""Candidate D: Decision 2 vs Decision 1 as a pairwise judge on the same 1,000 HelpSteer3 pairs.

    python analysis/d_compare.py [d2-2026-12-13 d1-2026-12-13 d1-2026-12-03]   # output pasted in docs/results.md D
"""
import json, sys, statistics as st
from collections import defaultdict
import numpy as np
sys.path.insert(0, "analysis"); import metrics as M
def load(tag, exp):
    last = {}
    for l in open(f"results/raw/{tag}/{exp}.jsonl"):
        r = json.loads(l)
        if r.get("ok"): last[r["rid"]] = r
    return list(last.values())
def judge(tag):
    by = defaultdict(dict); lab = {}; lat = []
    for r in load(tag, "E1"):
        if r.get("condition") != "main": continue
        by[r["pair_id"]][r["order"]] = M.p_first(r["parsed"]["p_a"], r["order"]); lab[r["pair_id"]] = r["label"]; lat.append(r["latency_ms"])
    return by, lab, lat
tags = sys.argv[1:] or ["d2-2026-12-13", "d1-2026-12-13", "d1-2026-12-03"]
J = {t: judge(t) for t in tags}
common = set.intersection(*[{p for p, o in J[t][0].items() if len(o) == 2} for t in tags])
ids = sorted(common); print("pairs with both orders in every run:", len(ids))
print("| run | accuracy | Brier | ECE | flips on order swap | mean abs gap between orders | latency p50 / p90 ms |")
print("|---|---:|---:|---:|---:|---:|---:|")
P = {}
for t in tags:
    by, lab, lat = J[t]
    a = np.array([by[i]["12"] for i in ids]); b = np.array([by[i]["21"] for i in ids]); y = np.array([lab[i] for i in ids])
    p = M.clip((a + b) / 2); P[t] = (p, y, a, b)
    flips = np.mean((a > 0.5) != (b > 0.5)); l = sorted(lat)
    print(f"| {t} | {M.accuracy(p, y):.3f} | {M.brier(p, y):.3f} | {M.ece(p, y):.3f} | {flips:.1%} | {np.mean(np.abs(a-b)):.3f} | {l[len(l)//2]:.0f} / {l[int(len(l)*.9)]:.0f} |")
t0, t1 = tags[0], tags[1]
(p0, y, *_), (p1, _, *_) = P[t0], P[t1]
for name, f in [("accuracy", M.accuracy), ("Brier", M.brier)]:
    d = M.bootstrap(lambda x0, x1, yy: f(x0, yy) - f(x1, yy), p0, p1, y)
    print(f"{t0} minus {t1} {name}: {f(p0,y)-f(p1,y):+.4f}, 95% CI [{d[0]:+.4f}, {d[1]:+.4f}]")
# E5: the judged pair alone (a) vs a2 = the same request again, c/d/f = beside other questions in one call
E5_NAMES = {"a2": "same request again", "c": "beside c", "d": "beside d", "f": "beside f (big)"}
def e5(tag):
    g = defaultdict(dict)
    for r in load(tag, "E5"): g[r["pair_id"]][r["condition"]] = r["parsed"]["p_a"]
    out = {}
    for c in ("a2", "c", "d", "f"):
        diffs = [abs(v[c] - v["a"]) for v in g.values() if c in v and "a" in v]
        if diffs: out[c] = (len(diffs), max(diffs), float(np.mean(diffs)))
    return out
print("\nE5: abs difference of p_a vs the pair asked alone (calls, max, mean)")
print("| run | " + " | ".join(E5_NAMES.values()) + " |"); print("|---|" + "---|" * len(E5_NAMES))
for t in tags:
    try: o = e5(t)
    except FileNotFoundError: print(f"| {t} | not run |"); continue
    print(f"| {t} | " + " | ".join(f"{o[c][0]}, {o[c][1]:.3f}, {o[c][2]:.4f}" if c in o else "" for c in E5_NAMES) + " |")
