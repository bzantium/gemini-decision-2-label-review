"""E6: pick the real labels the owner judges blind, then build the judging manifest.

    python bench/e6_select.py results/raw/<RUN_TAG> [--design clause] [--k 80]

Threshold: the 90th percentile of true-label scores on the 200 main segments (same design,
d2:high), so 90% of true labels pass. Of the 500 audit segments' real labels, k flagged (score above
the threshold) and k unflagged are drawn at random (seed 20261213); if fewer than k are flagged, all
flagged ones and as many unflagged. Writes results/human_judge/selection.jsonl (with group and score,
for the analysis only) and runs tools/judge_ui/make_manifest.py, whose manifest carries no group and
no score. The agent never judges these clips.
"""
import argparse
import json
import random
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "analysis"))
sys.path.insert(0, str(ROOT / "bench"))
import h1m  # noqa: E402
import labels as L  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("run")
ap.add_argument("--design", default=L.CHOSEN)
ap.add_argument("--k", type=int, default=80)
a = ap.parse_args()
recs = L.load([a.run])
exp = "E2" if a.design == "clause" else "E1"
segs, X = L.matrix(L.arm(recs, exp, "d2:high", a.design))
thr = float(np.quantile(X[:, 0], L.PASS))
e6 = {r["seg_id"]: r for r in recs if r["exp"] == "E6" and r.get("ok") and r["design"] == a.design}
info = {s["seg_id"]: s for s in h1m.load("audit")}
scored = [(sid, L.score(r)) for sid, r in sorted(e6.items())]
flag = [x for x in scored if x[1] > thr]
calm = [x for x in scored if x[1] <= thr]
rng = random.Random(20261213)
k = min(a.k, len(flag))
pick = [(x, "flagged") for x in rng.sample(flag, k)] + [(x, "unflagged") for x in rng.sample(calm, k)]
out = ROOT / "results/human_judge"
out.mkdir(parents=True, exist_ok=True)
with open(out / "selection.jsonl", "w") as f:
    for (sid, sc), g in pick:
        f.write(json.dumps({"id": sid, "clip": str(h1m.clip_path(info[sid]).relative_to(ROOT)),
                            "label": info[sid]["variants"]["true"], "group": g, "score": round(sc, 4),
                            "threshold": round(thr, 4)}) + "\n")
print(f"threshold {thr:.4f}; flagged {len(flag)} of {len(scored)}; picked {k} + {k}")
subprocess.run([sys.executable, str(ROOT / "tools/judge_ui/make_manifest.py"), str(out / "selection.jsonl")],
               cwd=ROOT, check=True)
