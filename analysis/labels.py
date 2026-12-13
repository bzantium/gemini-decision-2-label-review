"""Label review (Human-1M T2): raw JSONL -> results/lr_*.tsv -> AUTO blocks in docs/results.md.

    python analysis/labels.py results/raw/<RUN_TAG> [results/raw/<RUN_TAG2> ...]

Definitions (docs/plan.md):
- score = how doubtful the reviewer is of a label. whole design: P(no) of "is the label fully
  correct?". clause design: the largest P(no) over the label's clause questions (= 1 - min P(yes)).
- AUROC: corrupted labels (positive) vs true labels, pooled over the four corruption types, or one
  type vs true. 95% CIs: 1,000-sample bootstrap over segments (seed 0), paired when two configs
  are compared on the same segments. Segments from one Human-1M batch share a camera setup and a
  label style, so the headline and paired tables also give a batch-cluster bootstrap (whole
  batches resampled, 1,000 samples, seed 0).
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
import re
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


def seg_info():
    """{seg_id: segment record} from data/h1m/segments.jsonl (batch, vendor, variants, corrupted clause)."""
    p = os.path.join(ROOT, "data/h1m/segments.jsonl")
    if not os.path.exists(p):
        return {}
    return {r["seg_id"]: r for r in map(json.loads, open(p))}


SEGS = seg_info()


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


def boot_cluster(stat, X, groups, n=N_BOOT, seed=0):
    """Bootstrap that resamples whole groups (batches) with replacement; rows keep their group."""
    rng = np.random.default_rng(seed)
    groups = np.asarray(groups)
    ids = sorted(set(groups))
    rows = [np.flatnonzero(groups == g) for g in ids]
    vals = []
    for _ in range(n):
        pick = rng.integers(0, len(ids), len(ids))
        vals.append(stat(X[np.concatenate([rows[i] for i in pick])]))
    lo, hi = np.nanpercentile(np.array(vals), [2.5, 97.5])
    return float(lo), float(hi)


def batches(segs):
    return [SEGS[s]["batch"] if s in SEGS else s for s in segs]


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
    h = ["arm", "segments", "AUROC", "AUROC 95% CI", "AUROC 95% CI (batch cluster)", "true flagged (cross-fit)", "catch all", "catch hand",
         "catch action", "catch object", "catch absent", "flag at 0.5 true", "flag at 0.5 corrupted", "source"]
    rows = []
    for exp, cfg, des, vid, split, name in ARMS + chosen_arms():
        by = arm(recs, exp, cfg, des, vid, split)
        segs, X = matrix(by)
        if len(segs) < 10:
            continue
        F = crossfit_flags(X)
        rows.append([name, len(segs), r3(auroc_all(X)), ci(boot(auroc_all, X)),
                     ci(boot_cluster(auroc_all, X, batches(segs))), r3(F[:, 0].mean()),
                     r3(F[:, 1:].mean())] + [r3(F[:, j].mean()) for j in range(1, 5)] +
                    [r3((X[:, 0] > 0.5).mean()), r3((X[:, 1:] > 0.5).mean()), f"{recs_tag(by)}/{exp}.jsonl"])
    return h, rows


def recs_tag(by):
    for s in by.values():
        for r in s.values():
            return r["run_tag"]
    return ""


def paired_rows(recs):
    h = ["comparison", "segments", "AUROC A", "AUROC B", "B - A", "95% CI (paired)", "95% CI (paired, batch cluster)"]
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
        rows.append([name, len(segs), r3(auroc_all(XA)), r3(auroc_all(XB)), r3(d(XX)), ci(boot(d, XX)),
                     ci(boot_cluster(d, XX, batches(segs)))])
    return h, rows


def types(recs):
    """Per type for the main arm: AUROC, cross-fit catch with Wilson CI, reason accuracy."""
    h = ["type", "AUROC vs true", "catch (cross-fit)", "catch 95% CI (Wilson)", "reason right (all)", "reason right (flagged)",
         "same reason on true labels", "lift over default", "n"]
    by = main_arm(recs)
    segs, X = matrix(by)
    if len(segs) < 10:
        return h, []
    F = crossfit_flags(X)
    true_reason = collections.Counter(reason(by[s]["true"]) for s in segs)
    rows = []
    for j, t in enumerate(TYPES, 1):
        rs = [by[s][t] for s in segs]
        right = np.array([reason(r) == t for r in rs])
        k = int(F[:, j].sum())
        base = true_reason.get(t, 0) / len(segs)  # how often this reason is the top choice when nothing is wrong
        rows.append([t, r3(auroc_type(X, j)), r3(F[:, j].mean()), ci(wilson(k, len(segs))), r3(right.mean()),
                     r3(right[F[:, j]].mean()) if k else None, r3(base), r3(right.mean() - base), len(segs)])
    allr = np.array([reason(by[s][t]) == t for s in segs for t in TYPES])
    allf = F[:, 1:].ravel()
    rows.append(["all corrupted", r3(auroc_all(X)), r3(F[:, 1:].mean()), ci(wilson(int(allf.sum()), allf.size)),
                 r3(allr.mean()), r3(allr[allf].mean()) if allf.any() else None, None, None, allf.size])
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


def clauses(text):
    """Same split as bench/h1m.py clauses() (kept here so analysis needs no pyarrow)."""
    out = []
    for c in text.strip().rstrip(".").split(","):
        c = re.sub(r"^\s*and\s+", "", c).strip()
        if c:
            out.append(c)
    return out


def hand_kind(seg_id):
    """'left/right' when the hand swap flips left and right, 'both to one' when it replaces 'both'."""
    sg = SEGS.get(seg_id)
    if not sg or "hand" not in sg.get("corrupted_clause", {}):
        return None
    k = sg["corrupted_clause"]["hand"]
    parts = clauses(sg["variants"]["true"])
    clause = parts[k] if k < len(parts) else ""
    return "both to one" if re.search(r"\bboth\s+hands?\b", clause, re.I) else "left/right"


def hand_kinds(recs):
    """Hand swaps by kind: cross-fit catch with video (main arm) and without it (E2b)."""
    h = ["arm", "hand swap kind", "swaps", "flagged (cross-fit)", "catch"]
    rows = []
    for exp, vid, name in ((("E2" if CHOSEN == "clause" else "E1"), True, "with video"), ("E2b", False, "label only")):
        by = arm(recs, exp, "d2:high", CHOSEN, vid)
        segs, X = matrix(by)
        if len(segs) < 10:
            continue
        F = crossfit_flags(X)
        kinds = np.array([hand_kind(s) for s in segs])
        for k in ("left/right", "both to one"):
            m = kinds == k
            rows.append([f"{exp} {name}", k, int(m.sum()), int(F[m, 1].sum()), r3(F[m, 1].mean()) if m.any() else None])
    return h, rows


def clause_flags(recs):
    """True labels flagged at the cross-fit threshold, by the segment's clause count (main arm and E2b)."""
    h = ["arm", "clauses", "true labels", "flagged (cross-fit)", "flag rate"]
    rows = []
    for exp, vid, name in ((("E2" if CHOSEN == "clause" else "E1"), True, "with video"), ("E2b", False, "label only")):
        by = arm(recs, exp, "d2:high", CHOSEN, vid)
        segs, X = matrix(by)
        if len(segs) < 10:
            continue
        F = crossfit_flags(X)
        nc = np.array([by[s]["true"]["true_n_clauses"] for s in segs])
        for k in sorted(set(nc)):
            m = nc == k
            rows.append([f"{exp} {name}", int(k), int(m.sum()), int(F[m, 0].sum()), r3(F[m, 0].mean())])
    return h, rows


def type_overlap(recs):
    """Per type: corrupted labels flagged with video, without it, and by both (cross-fit, same segments)."""
    h = ["type", "segments", "flagged with video", "flagged label only", "flagged by both"]
    A = arm(recs, ("E2" if CHOSEN == "clause" else "E1"), "d2:high", CHOSEN)
    B = arm(recs, "E2b", "d2:high", CHOSEN, False)
    segs = sorted(s for s in A if s in B and all(v in A[s] and v in B[s] for v in VARS))
    if len(segs) < 10:
        return h, []
    FA, FB = crossfit_flags(matrix(A, segs)[1]), crossfit_flags(matrix(B, segs)[1])
    return h, [[t, len(segs), int(FA[:, j].sum()), int(FB[:, j].sum()), int((FA[:, j] & FB[:, j]).sum())]
               for j, t in enumerate(TYPES, 1)]


REPEATS = [  # (exp, what it repeats)
    ("E5", "same request again (cached file URI)"),
    ("E1h", "E1 rerun at a clean commit (provenance check, review E3-4)"),
    ("E5b", "same clip uploaded again (new file URI, review E3-8)"),
]


def repeat(recs):
    """E5 and the checks: the same calls again; bitwise equality of every probability vs the main arm."""
    h = ["arm", "what", "calls paired", "identical (all probabilities)", "max abs diff", "same top reason", "source"]
    exp = "E2" if CHOSEN == "clause" else "E1"
    A = {(r["seg_id"], r["variant"]): r for r in recs
         if r["exp"] == exp and r["config"] == "d2:high" and r["design"] == CHOSEN and r.get("ok")}
    rows = []
    for rexp, what in REPEATS:
        B = {(r["seg_id"], r["variant"]): r for r in recs if r["exp"] == rexp and r["design"] == CHOSEN and r.get("ok")}
        keys = sorted(set(A) & set(B))
        if not keys:
            continue
        same, diffs, rsame = 0, [], 0
        for k in keys:
            pa, pb = A[k]["answers"], B[k]["answers"]
            d = max(abs(pa[q]["probabilities"][c] - pb[q]["probabilities"].get(c, -9)) for q in pa
                    for c in pa[q]["probabilities"])
            diffs.append(d)
            same += d == 0
            rsame += reason(A[k]) == reason(B[k])
        tag = next(iter(B.values()))["run_tag"]
        rows.append([f"{exp} vs {rexp}, d2:high, {CHOSEN}", what, len(keys), same, r3(max(diffs)), rsame,
                     f"{tag}/{rexp}.jsonl"])
    return h, rows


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


def bars(recs):
    """The cross-fit bars of the main arm: each half's bar comes from the other half's true labels."""
    h = ["arm", "half scored", "true labels that set the bar", "bar", "true flagged", "corrupted flagged"]
    segs, X = matrix(main_arm(recs))
    if len(segs) < 10:
        return h, []
    f = folds(len(X))
    rows = []
    for k in (0, 1):
        thr = float(np.quantile(X[f != k, 0], PASS))
        Xk = X[f == k]
        rows.append([f"E1 {CHOSEN}, d2:high", k + 1, int((f != k).sum()), r3(thr), r3((Xk[:, 0] > thr).mean()),
                     r3((Xk[:, 1:] > thr).mean())])
    return h, rows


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
    for split in ("main", "audit"):
        sg = [r for r in SEGS.values() if r.get("split") == split]
        if not sg:
            continue
        vc = collections.Counter(r["vendor"] for r in sg).most_common()
        rows += [[f"{split} split: segments", len(sg)], [f"{split} split: batches", len({r['batch'] for r in sg})],
                 [f"{split} split: segments per vendor", " / ".join(str(n) for _, n in vc)]]
    return ["item", "value"], rows


TABLES = {"lr_dataset": dataset, "lr_e0": e0, "lr_headline": headline, "lr_paired": paired_rows, "lr_types": types,
          "lr_type_diffs": type_diffs, "lr_reasons": reasons, "lr_clauses": clause_counts, "lr_repeat": repeat,
          "lr_audit": audit, "lr_cost": cost, "lr_hand_kinds": hand_kinds, "lr_clause_flags": clause_flags,
          "lr_type_overlap": type_overlap, "lr_bars": bars}


def env(dirs):
    """results/env.tsv: provenance of every runner process of these run tags, from <exp>.meta.jsonl."""
    h = ["source", "git_sha", "code_hash", "time", "python", "versions", "argv"]
    rows = []
    for d in dirs:
        for f in sorted(os.listdir(d)):
            if f.endswith(".meta.jsonl"):
                for line in open(os.path.join(d, f)):
                    m = json.loads(line)
                    rows.append([f"{os.path.basename(os.path.normpath(d))}/{f[:-len('.meta.jsonl')]}.jsonl",
                                 m.get("git_sha", ""), m.get("code_hash", ""), m.get("time", ""), m.get("python", ""),
                                 " ".join(f"{k}={v}" for k, v in m.get("versions", {}).items()),
                                 " ".join(m.get("argv", []))])
    return h, rows


def main(dirs):
    recs = load(dirs)
    print("wrote", S.write_tsv("env", *env(dirs)))
    tables = {k: f(recs) for k, f in TABLES.items()}
    for k, (h, rows) in tables.items():
        print("wrote", S.write_tsv(k, h, rows), f"({len(rows)} rows)")
    print("refreshed:", ", ".join(S.refresh_docs(tables, [os.path.join(ROOT, "docs/results.md")])) or "none")
    return tables


if __name__ == "__main__":
    main(sys.argv[1:])
