"""Build the blind manifest for the owner's E6 verdicts.

    python3 tools/judge_ui/make_manifest.py selection.jsonl [--seed 20261213]

selection.jsonl: one line per clip with id, clip (mp4 path), label, group ("flagged" or "unflagged").
Writes results/human_judge/manifest.json (shuffled, id/clip/label only: no group, no score) and
results/human_judge/key.json (id -> group) for the analysis. Because the order is random, any prefix the owner
finishes is a random subsample of both groups.
"""
import argparse, json, os, random
ap = argparse.ArgumentParser(); ap.add_argument("selection"); ap.add_argument("--seed", type=int, default=20261213)
a = ap.parse_args()
rows = [json.loads(l) for l in open(a.selection)]
random.Random(a.seed).shuffle(rows)
os.makedirs("results/human_judge", exist_ok=True)
json.dump({"items": [{"id": r["id"], "clip": r["clip"], "label": r["label"]} for r in rows]}, open("results/human_judge/manifest.json", "w"), indent=1)
json.dump({r["id"]: r["group"] for r in rows}, open("results/human_judge/key.json", "w"), indent=1)
print(len(rows), "clips;", {g: sum(r["group"] == g for r in rows) for g in ("flagged", "unflagged")})
