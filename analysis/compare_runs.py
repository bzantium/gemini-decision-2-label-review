"""Compare a rerun's records with a committed run, call by call (same rid), on the answers.

    uv run python analysis/compare_runs.py results/raw/<new tag>/E1.jsonl results/raw/label-2026-12-13/E1.jsonl

Prints how many calls match on every answer probability exactly, and the largest difference.
Decision 2 returned bitwise identical answers on repeat calls here (docs/results.md lr_repeat).
"""
from __future__ import annotations

import json
import sys


def load(path):
    out = {}
    for line in open(path):
        r = json.loads(line)
        if r.get("ok"):
            out[r["rid"]] = r["answers"]
    return out


def main(new, ref):
    a, b = load(new), load(ref)
    common = sorted(set(a) & set(b))
    same, worst = 0, 0.0
    for rid in common:
        diffs = [abs(a[rid][q]["probabilities"][k] - b[rid][q]["probabilities"][k])
                 for q in b[rid] for k in b[rid][q]["probabilities"]]
        worst = max(worst, max(diffs))
        same += max(diffs) == 0
    print(f"{len(a)} calls in the rerun, {len(common)} also in the reference; "
          f"{same} identical, largest probability difference {worst:.4f}")
    return 0 if common and same == len(common) else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
