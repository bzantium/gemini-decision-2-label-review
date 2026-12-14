"""E6: the owner's blind verdicts on real Human-1M labels vs Decision 2's flag at the bar.
Reads results/human_judge/{key.json,verdicts.jsonl} (last verdict per clip wins, undo removes it),
prints counts per group with exact (Clopper-Pearson) 95% intervals and a one-sided Fisher test,
and writes results/human_judge/summary.json.

    python3 analysis/e6_human.py
"""
import collections
import json
import os
from math import comb

HJ = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results", "human_judge")


def tail(k, n, p, upper):
    r = range(k, n + 1) if upper else range(0, k + 1)
    return sum(comb(n, j) * p**j * (1 - p) ** (n - j) for j in r)


def cp(k, n, a=0.05):
    grid = [i / 10000 for i in range(10001)]
    lo = 0.0 if k == 0 else next(p for p in grid if tail(k, n, p, True) > a / 2)
    hi = 1.0 if k == n else next(p for p in reversed(grid) if tail(k, n, p, False) > a / 2)
    return round(lo, 3), round(hi, 3)


key = json.load(open(os.path.join(HJ, "key.json")))
last = {}
for line in open(os.path.join(HJ, "verdicts.jsonl")):
    r = json.loads(line)
    if r.get("undo"):
        last.pop(r["id"], None)
    else:
        last[r["id"]] = r["verdict"]
out = {}
for g in ("flagged", "unflagged"):
    c = collections.Counter(v for i, v in last.items() if key[i] == g)
    judged = sum(c.values()) - c["unclear"]
    wrong = judged - c["correct"]
    out[g] = {"judged": judged, "wrong": wrong, "share_wrong": round(wrong / judged, 3) if judged else None,
              "ci95": cp(wrong, judged) if judged else None, "by_reason": dict(c)}
f, u = out["flagged"], out["unflagged"]
W, N = f["wrong"] + u["wrong"], f["judged"] + u["judged"]
# one-sided Fisher: P(at least f.wrong of the W wrong labels land in the flagged group by chance)
out["fisher_one_sided_p"] = sum(comb(W, k) * comb(N - W, f["judged"] - k) for k in range(f["wrong"], min(W, f["judged"]) + 1)) / comb(N, f["judged"])
json.dump(out, open(os.path.join(HJ, "summary.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
