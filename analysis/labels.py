"""Label review (Human-1M T2): raw JSONL -> results/lr_*.tsv -> AUTO blocks in docs/results.md.

    python analysis/labels.py results/raw/<RUN_TAG> [results/raw/<RUN_TAG2> ...]

Definitions (docs/plan.md):
- score = how doubtful the reviewer is of a label. whole design: P(no) of "is the label fully
  correct?". clause design: the largest P(no) over the label's clause questions (= 1 - min P(yes)).
- AUROC: corrupted labels (positive) vs true labels, pooled over the four corruption types, or one
  type vs true. 95% CIs: 1,000-sample bootstrap over segments (seed 0), paired when two configs
  are compared on the same segments.
- threshold: set on true labels only so 90% of them pass (flag = score above the 90th percentile
  of true-label scores), cross-fitted: 2 folds over segments, each fold's threshold comes from the
  other fold's true labels. catch rate = share of corrupted labels flagged.
- reason accuracy: the reason question's top choice equals the corruption type.
"""
from __future__ import annotations

import collections
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import metrics as M  # noqa: E402
import summary as S  # noqa: E402  (write_tsv, md_table, refresh_docs)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TYPES = ["hand", "action", "object", "absent"]
VARS = ["true"] + TYPES
PASS = 0.90
N_BOOT = 1000
# The design the rest of the plan uses (E2b, E3, E5, E6). Decision rule (docs/plan.md, H4): per-clause
# if its AUROC beats the whole-label question with a paired CI excluding 0, otherwise whole.
# Result (label-2026-12-13): per-clause AUROC 0.769 vs whole 0.819, paired diff -0.050 [-0.064, -0.036],
# so the rule picks whole.
CHOSEN = os.environ.get("LR_CHOSEN", "whole")


def load(dirs):
    recs = []
    for d in dirs:
        for f in sorted(os.listdir(d)):
            if f.endswith(".jsonl") and not f.endswith(".meta.jsonl"):
                for line in open(os.path.join(d, f)):
                    r = json.loads(line)
                    if "seg_id" in r:
                        recs.append(r)
    last = {}
    for r in recs:  # a later ok record of the same rid wins; failures never replace an ok one
        if r.get("ok") or r["rid"] not in last or not last[r["rid"]].get("ok"):
            last[r["rid"]] = r
    return list(last.values())


def score(r):
    a = r["answers"]
    if r["design"] == "whole":
        return float(a["label_ok"]["probabilities"].get("no", 0.0))
    return max(float(v["probabilities"].get("no", 0.0)) for k, v in a.items() if k.startswith("c"))


def reason(r):
    p = r["answers"]["reason"]["probabilities"]
    return max(p, key=p.get)


def arm(recs, exp, config, design, video=True, split="main", rep=0):
    """{seg_id: {variant: rec}} for complete segments only (all variants ok)."""
    by = collections.defaultdict(dict)
    for r in recs:
        if (r["exp"], r["config"], r["design"], r["video"], r["split"], r.get("rep", 0)) == (exp, config, design, video, split, rep) and r.get("ok"):
            by[r["seg_id"]][r["variant"]] = r
    return by


def matrix(by, segs=None, variants=VARS):
    segs = sorted(s for s in by if all(v in by[s] for v in variants)) if segs is None else segs
    return segs, np.array([[score(by[s][v]) for v in variants] for s in segs])


def auroc_all(X):
    n = len(X)
    return M.auroc(np.concatenate([X[:, 0], X[:, 1:].ravel()]), np.r_[np.zeros(n), np.ones(X[:, 1:].size)])


def auroc_type(X, j):
    n = len(X)
    return M.auroc(np.r_[X[:, 0], X[:, j]], np.r_[np.zeros(n), np.ones(n)])


def folds(n, seed=0):
    perm = np.random.default_rng(seed).permutation(n)
    f = np.zeros(n, int)
    f[perm[n // 2:]] = 1
    return f


def crossfit_flags(X):
    """Boolean flags (n x 5) with each fold's threshold from the other fold's true labels."""
    f = folds(len(X))
    F = np.zeros_like(X, bool)
    for k in (0, 1):
        thr = np.quantile(X[f != k, 0], PASS)
        F[f == k] = X[f == k] > thr
    return F


def wilson(k, n, z=1.96):
    if n == 0:
        return float("nan"), float("nan")
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def boot(stat, X, n=N_BOOT, seed=0):
    rng = np.random.default_rng(seed)
    m = len(X)
    vals = np.array([stat(X[rng.integers(0, m, m)]) for _ in range(n)])
    lo, hi = np.nanpercentile(vals, [2.5, 97.5])
    return float(lo), float(hi)


def r3(x):
    return None if x is None or (isinstance(x, float) and math.isnan(x)) else round(float(x), 3)


def ci(t):
    return f"[{t[0]:.3f}, {t[1]:.3f}]"


ARMS = [  # (exp, config, design, video, split, label)
    ("E1", "d2:high", "whole", True, "main", "E1 whole-label, d2:high"),
    ("E2", "d2:high", "clause", True, "main", "E2 per-clause, d2:high"),
]


def chosen_arms():
    return [
        ("E2b", "d2:high", CHOSEN, False, "main", f"E2b {CHOSEN}, d2:high, no video"),
        ("E3", "d1:high", CHOSEN, True, "main", f"E3 {CHOSEN}, d1:high"),
    ]


def main_arm(recs):
    exp = "E2" if CHOSEN == "clause" else "E1"
    return arm(recs, exp, "d2:high", CHOSEN)


def headline(recs):
    h = ["arm", "segments", "AUROC", "AUROC 95% CI", "true flagged (cross-fit)", "catch all", "catch hand",
         "catch action", "catch object", "catch absent", "flag at 0.5 true", "flag at 0.5 corrupted", "source"]
    rows = []
    for exp, cfg, des, vid, split, name in ARMS + chosen_arms():
        by = arm(recs, exp, cfg, des, vid, split)
        segs, X = matrix(by)
        if len(segs) < 10:
            continue
        F = crossfit_flags(X)
        rows.append([name, len(segs), r3(auroc_all(X)), ci(boot(auroc_all, X)), r3(F[:, 0].mean()),
                     r3(F[:, 1:].mean())] + [r3(F[:, j].mean()) for j in range(1, 5)] +
                    [r3((X[:, 0] > 0.5).mean()), r3((X[:, 1:] > 0.5).mean()), f"{recs_tag(by)}/{exp}.jsonl"])
    return h, rows


def recs_tag(by):
    for s in by.values():
        for r in s.values():
            return r["run_tag"]
    return ""


def paired_rows(recs):
    h = ["comparison", "segments", "AUROC A", "AUROC B", "B - A", "95% CI (paired)"]
    rows = []
    pairs = [
        ("per-clause (B) vs whole-label (A), d2:high", ("E1", "d2:high", "whole", True), ("E2", "d2:high", "clause", True), None),
        (f"Decision 1 high (B) vs Decision 2 high (A), {CHOSEN}", (("E2" if CHOSEN == "clause" else "E1"), "d2:high", CHOSEN, True),
         ("E3", "d1:high", CHOSEN, True), None),
        (f"label only (B) vs with video (A), d2:high, {CHOSEN}", (("E2" if CHOSEN == "clause" else "E1"), "d2:high", CHOSEN, True),
         ("E2b", "d2:high", CHOSEN, False), None),
        (f"Decision 2 low (B) vs high (A), {CHOSEN}", (("E2" if CHOSEN == "clause" else "E1"), "d2:high", CHOSEN, True),
         ("E3", "d2:low", CHOSEN, True), "small"),
        (f"Decision 1 default (B) vs high (A), {CHOSEN}", ("E3", "d1:high", CHOSEN, True), ("E3", "d1:default", CHOSEN, True), "small"),
        (f"Decision 1 default (B) vs Decision 2 low (A), {CHOSEN}", ("E3", "d2:low", CHOSEN, True), ("E3", "d1:default", CHOSEN, True), "small"),
    ]
    for name, a, b, _ in pairs:
        A, B = arm(recs, *a), arm(recs, *b)
        segs = sorted(s for s in A if s in B and all(v in A[s] and v in B[s] for v in VARS))
        if len(segs) < 10:
            continue
        _, XA = matrix(A, segs)
        _, XB = matrix(B, segs)
        XX = np.concatenate([XA, XB], 1)
        d = lambda Z: auroc_all(Z[:, 5:]) - auroc_all(Z[:, :5])  # noqa: E731
        rows.append([name, len(segs), r3(auroc_all(XA)), r3(auroc_all(XB)), r3(d(XX)), ci(boot(d, XX))])
    return h, rows


def types(recs):
    """Per type for the main arm: AUROC, cross-fit catch with Wilson CI, reason accuracy."""
    h = ["type", "AUROC vs true", "catch (cross-fit)", "catch 95% CI (Wilson)", "reason right (all)", "reason right (flagged)",
         "n"]
    by = main_arm(recs)
    segs, X = matrix(by)
    if len(segs) < 10:
        return h, []
    F = crossfit_flags(X)
    rows = []
    for j, t in enumerate(TYPES, 1):
        rs = [by[s][t] for s in segs]
        right = np.array([reason(r) == t for r in rs])
        k = int(F[:, j].sum())
        rows.append([t, r3(auroc_type(X, j)), r3(F[:, j].mean()), ci(wilson(k, len(segs))), r3(right.mean()),
                     r3(right[F[:, j]].mean()) if k else None, len(segs)])
    allr = np.array([reason(by[s][t]) == t for s in segs for t in TYPES])
    allf = F[:, 1:].ravel()
    rows.append(["all corrupted", r3(auroc_all(X)), r3(F[:, 1:].mean()), ci(wilson(int(allf.sum()), allf.size)),
                 r3(allr.mean()), r3(allr[allf].mean()) if allf.any() else None, allf.size])
    return h, rows


def type_diffs(recs):
    """H2: catch-rate differences between types, cross-fit, bootstrap CI over segments."""
    h = ["difference", "catch A", "catch B", "A - B", "95% CI"]
    segs, X = matrix(main_arm(recs))
    if len(segs) < 10:
        return h, []
    rows = []
    for a, b in [("object", "hand"), ("object", "action"), ("absent", "hand"), ("absent", "action"),
                 ("absent", "object"), ("action", "hand")]:
        ja, jb = VARS.index(a), VARS.index(b)
        st = lambda Z: crossfit_flags(Z)[:, ja].mean() - crossfit_flags(Z)[:, jb].mean()  # noqa: E731
        F = crossfit_flags(X)
        rows.append([f"{a} - {b}", r3(F[:, ja].mean()), r3(F[:, jb].mean()), r3(st(X)), ci(boot(st, X))])
    return h, rows


def reasons(recs):
    """Confusion: corruption type (rows) x top reason (columns), main arm, all corrupted labels."""
    h = ["corruption", *TYPES, "n"]
    by = main_arm(recs)
    segs, _ = matrix(by)
    rows = []
    for t in TYPES:
        c = collections.Counter(reason(by[s][t]) for s in segs)
        rows.append([t] + [c.get(x, 0) for x in TYPES] + [len(segs)])
    c = collections.Counter(reason(by[s]["true"]) for s in segs)
    rows.append(["(true label)"] + [c.get(x, 0) for x in TYPES] + [len(segs)])
    return h, rows


def clause_counts(recs):
    """P2-5: AUROC and mean true-label score by the segment's clause count, both designs."""
    h = ["design", "clauses", "segments", "AUROC", "mean score true", "mean score corrupted"]
    rows = []
    for exp, des in (("E1", "whole"), ("E2", "clause")):
        by = arm(recs, exp, "d2:high", des)
        segs, X = matrix(by)
        if not segs:
            continue
        nc = np.array([by[s]["true"]["true_n_clauses"] for s in segs])
        for k in sorted(set(nc)):
            Xk = X[nc == k]
            rows.append([des, int(k), len(Xk), r3(auroc_all(Xk)) if len(Xk) > 1 else None, r3(Xk[:, 0].mean()),
                         r3(Xk[:, 1:].mean())])
    return h, rows


def repeat(recs):
    """E5: the same calls again; bitwise equality of every probability."""
    h = ["arm", "calls paired", "identical (all probabilities)", "max abs diff", "same top reason"]
    exp = "E2" if CHOSEN == "clause" else "E1"
    A = {(r["seg_id"], r["variant"]): r for r in recs if r["exp"] == exp and r["config"] == "d2:high" and r.get("ok")}
    B = {(r["seg_id"], r["variant"]): r for r in recs if r["exp"] == "E5" and r.get("ok")}
    keys = sorted(set(A) & set(B))
    if not keys:
        return h, []
    same, diffs, rsame = 0, [], 0
    for k in keys:
        pa, pb = A[k]["answers"], B[k]["answers"]
        d = max(abs(pa[q]["probabilities"][c] - pb[q]["probabilities"].get(c, -9)) for q in pa for c in pa[q]["probabilities"])
        diffs.append(d)
        same += d == 0
        rsame += reason(A[k]) == reason(B[k])
    return h, [[f"{exp} vs E5, d2:high, {CHOSEN}", len(keys), same, r3(max(diffs)) if diffs else None, rsame]]


def cost(recs):
    h = ["exp", "config", "design", "video", "calls ok", "calls failed", "median input tokens", "latency p50 ms",
         "latency p90 ms"]
    g = collections.defaultdict(list)
    for r in recs:
        g[(r["exp"], r["config"], r["design"], r["video"])].append(r)
    rows = []
    for k in sorted(g):
        ok = [r for r in g[k] if r.get("ok")]
        lat = [r["latency_ms"] for r in ok if r.get("latency_ms")]
        tok = [(r.get("usage") or {}).get("total_input_tokens") for r in ok]
        tok = [t for t in tok if t]
        rows.append([*k[:3], "yes" if k[3] else "no", len(ok), len(g[k]) - len(ok),
                     int(np.median(tok)) if tok else None,
                     int(np.percentile(lat, 50)) if lat else None, int(np.percentile(lat, 90)) if lat else None])
    return h, rows


def audit(recs):
    """E6: real (true) labels of 500 more segments at the threshold fit on all main true labels."""
    h = ["arm", "segments", "threshold", "flagged", "flag rate", "flag rate 95% CI (Wilson)"]
    segs, X = matrix(main_arm(recs))
    exp = "E2" if CHOSEN == "clause" else "E1"
    E6 = [r for r in recs if r["exp"] == "E6" and r.get("ok") and r["design"] == CHOSEN]
    if len(segs) < 10 or not E6:
        return h, []
    thr = float(np.quantile(X[:, 0], PASS))
    s = np.array([score(r) for r in E6])
    k = int((s > thr).sum())
    return h, [[f"E6 true labels, d2:high, {CHOSEN} (threshold from {exp} main true labels)", len(s), r3(thr), k,
                r3(k / len(s)), ci(wilson(k, len(s)))]]


def e0(recs):
    """Corruption validity audit (agent, frame strips): data/h1m/e0_audit.jsonl."""
    h = ["type", "audited", "valid (label wrong for the clip)", "invalid (corruption still true)", "unclear",
         "invalid rate"]
    p = os.path.join(ROOT, "data/h1m/e0_audit.jsonl")
    if not os.path.exists(p):
        return h, []
    rows_in = [json.loads(l) for l in open(p)]
    rows = []
    for t in TYPES:
        rs = [r for r in rows_in if r["type"] == t]
        c = collections.Counter(r["verdict"] for r in rs)
        n = len(rs)
        rows.append([t, n, c["valid"], c["invalid"], c["unclear"], r3(c["invalid"] / n) if n else None])
    return h, rows


def dataset(recs):
    p = os.path.join(ROOT, "data/h1m/build.json")
    if not os.path.exists(p):
        return ["item", "value"], []
    b = json.load(open(p))
    rows = [["batches", len(b["batches"])], ["vendors", len(b["vendors"])], ["segments picked", b["picked"]]]
    rows += [[k.replace("_", " "), v] for k, v in sorted(b["counts"].items())]
    return ["item", "value"], rows


TABLES = {"lr_dataset": dataset, "lr_e0": e0, "lr_headline": headline, "lr_paired": paired_rows, "lr_types": types,
          "lr_type_diffs": type_diffs, "lr_reasons": reasons, "lr_clauses": clause_counts, "lr_repeat": repeat,
          "lr_audit": audit, "lr_cost": cost}


def main(dirs):
    recs = load(dirs)
    tables = {k: f(recs) for k, f in TABLES.items()}
    for k, (h, rows) in tables.items():
        print("wrote", S.write_tsv(k, h, rows), f"({len(rows)} rows)")
    print("refreshed:", ", ".join(S.refresh_docs(tables, [os.path.join(ROOT, "docs/results.md")])) or "none")
    return tables


if __name__ == "__main__":
    main(sys.argv[1:])
