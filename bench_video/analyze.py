"""Tables for candidate A from results/raw/<tag>/video.jsonl."""
import json, sys, statistics as st, random
from collections import defaultdict
tag = sys.argv[1]
recs = [json.loads(l) for l in open(f"results/raw/{tag}/video.jsonl")]
last = {}
for r in recs: last[(r["video_id"], r["config"])] = r
rows = defaultdict(list); lat = defaultdict(list); tok = defaultdict(list); fails = defaultdict(int)
for (v, cfg), r in last.items():
    if not r["ok"]: fails[cfg] += 1; continue
    lat[cfg].append(r["latency_ms"]); tok[cfg].append((r.get("usage") or {}).get("total_input_tokens", 0))
    for q, g in r["gold"].items():
        a = r["answers"][q]; p = {k: float(x) for k, x in (a["probabilities"] or {}).items()}
        brier = sum((p.get(k, 0) - (1 if k == g else 0)) ** 2 for k in set(p) | {g})
        rows[cfg].append({"v": v, "q": q, "ok": a["choice"] == g, "conf": a["confidence"], "brier": brier,
                          "area": r["qmeta"][q]["area"]})
def ece(xs, b=10):
    bins = defaultdict(list)
    for x in xs: bins[min(b - 1, int(x["conf"] * b))].append(x)
    return sum(len(v) / len(xs) * abs(st.mean(y["ok"] for y in v) - st.mean(y["conf"] for y in v)) for v in bins.values())
def boot(xs, f, n=1000):
    rng = random.Random(0); vs = sorted(set(x["v"] for x in xs)); by = defaultdict(list)
    for x in xs: by[x["v"]].append(x)
    out = sorted(f([y for v in rng.choices(vs, k=len(vs)) for y in by[v]]) for _ in range(n))
    return out[25], out[974]
print("| config | questions | accuracy (95% CI) | mean conf | ECE | Brier | latency p50 / p90 ms | input tokens / call | failed calls |")
print("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
for cfg in sorted(rows):
    xs = rows[cfg]; acc = st.mean(x["ok"] for x in xs); lo, hi = boot(xs, lambda z: st.mean(x["ok"] for x in z))
    l = sorted(lat[cfg])
    print(f"| {cfg} | {len(xs)} | {acc:.3f} ({lo:.3f}-{hi:.3f}) | {st.mean(x['conf'] for x in xs):.3f} | {ece(xs):.3f} | "
          f"{st.mean(x['brier'] for x in xs):.3f} | {l[len(l)//2]:.0f} / {l[int(len(l)*.9)]:.0f} | {st.mean(tok[cfg]):.0f} | {fails[cfg]} |")
print("\nAccuracy by area")
areas = sorted(set(x["area"] for xs in rows.values() for x in xs))
print("| config | " + " | ".join(f"{a} (n)" for a in areas) + " |"); print("|---|" + "---:|" * len(areas))
for cfg in sorted(rows):
    cells = []
    for a in areas:
        z = [x for x in rows[cfg] if x["area"] == a]; cells.append(f"{st.mean(x['ok'] for x in z):.3f} ({len(z)})" if z else "-")
    print(f"| {cfg} | " + " | ".join(cells) + " |")
# paired: d2:high vs d1:default and d1:high, same questions
def key(x): return (x["v"], x["q"])
for a_, b_ in [("d2:high", "d1:high"), ("d2:low", "d1:default"), ("d2:high", "d2:low")]:
    if a_ in rows and b_ in rows:
        A = {key(x): x for x in rows[a_]}; B = {key(x): x for x in rows[b_]}; ks = sorted(set(A) & set(B))
        diffs = [{"v": k[0], "d": A[k]["ok"] - B[k]["ok"]} for k in ks]
        lo, hi = boot([dict(d, ok=d["d"]) for d in diffs], lambda z: st.mean(x["ok"] for x in z))
        print(f"\n{a_} minus {b_}: accuracy diff {st.mean(d['d'] for d in diffs):+.3f} (95% CI {lo:+.3f} to {hi:+.3f}), n={len(ks)}")
# confidence threshold table: keep answers with conf >= t
print("\nSelective accuracy (answers kept at confidence >= t)")
print("| config | " + " | ".join(f"t={t}" for t in (0.5, 0.7, 0.9)) + " |"); print("|---|---:|---:|---:|")
for cfg in sorted(rows):
    cells = []
    for t in (0.5, 0.7, 0.9):
        z = [x for x in rows[cfg] if x["conf"] >= t]
        cells.append(f"{st.mean(x['ok'] for x in z):.3f} ({len(z)/len(rows[cfg]):.0%} kept)" if z else "-")
    print(f"| {cfg} | " + " | ".join(cells) + " |")
