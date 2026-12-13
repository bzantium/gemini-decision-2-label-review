"""Candidate A: Perception Test multiple-choice video QA on Decision 2 (low/medium/high) and
Decision 1. Each video is uploaded once through the Files API; every call asks all of that video's
questions at once. One JSONL record per call, resumable.
  python bench_video/run.py --tag <tag> [--configs d2:low,d2:medium,d2:high,d1:default] [--workers 6]"""
import argparse, json, os, sys, threading, time, datetime as dt
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from google import genai
ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("BENCH_PACKAGES", "google-genai")
sys.path.insert(0, str(ROOT / "bench"))
import harness  # noqa: E402
D = ROOT / ".cache/data/ptest"
MODELS = {"d2": os.environ.get("DECISION_MODEL", "gemini-decision-2-eap"), "d1": "gemini-decision-1"}  # records keep the id
ap = argparse.ArgumentParser()
ap.add_argument("--tag", required=True)
ap.add_argument("--configs", default="d2:low,d2:medium,d2:high,d1:default")
ap.add_argument("--workers", type=int, default=6)
ap.add_argument("--n", type=int, default=0)
ap.add_argument("--alone", action="store_true", help="one call per question instead of per clip")
a = ap.parse_args()
c = genai.Client(http_options={"api_version": "v1beta"})
ann = json.load(open(D / "mc_question_valid.json"))
vids = json.load(open(D / "subset.json"))
if a.n: vids = vids[: a.n]
out = ROOT / "results/raw" / a.tag; out.mkdir(parents=True, exist_ok=True)
rec_f = out / "video.jsonl"; up_f = ROOT / ".cache/uploads.json"
uploads = json.loads(up_f.read_text()) if up_f.exists() else {}
done = set()
if rec_f.exists():
    for l in rec_f.read_text().splitlines():
        r = json.loads(l)
        if r.get("ok") or r.get("status") == 400: done.add((r["video_id"], r["config"], r.get("only")))
lock = threading.Lock()

def upload(vid):
    for attempt in range(5):
        try:
            return _upload(vid)
        except Exception:
            if attempt == 4: raise
            time.sleep(5 * 2 ** attempt)

def _upload(vid):
    u = uploads.get(vid)
    if u and time.time() - u["t"] < 40 * 3600: return u["uri"]
    f = c.files.upload(file=str(D / "valid" / f"{vid}.mp4"))
    while getattr(f.state, "name", str(f.state)) == "PROCESSING":
        time.sleep(2); f = c.files.get(name=f.name)
    with lock:
        uploads[vid] = {"uri": f.uri, "t": time.time()}; up_f.write_text(json.dumps(uploads))
    return f.uri

def mcq(vid, only):
    return [q for q in ann[vid]["mc_question"] if only is None or q["id"] == only]

def call(vid, cfg, only=None):
    m, res = cfg.split(":")
    qs = {f"q{q['id']}": {"type": "choice", "instructions": q["question"],
                          "criteria": {str(i): o for i, o in enumerate(q["options"])}} for q in mcq(vid, only)}
    gold = {f"q{q['id']}": str(q["answer_id"]) for q in mcq(vid, only)}
    meta = {q_: {"area": q["area"], "reasoning": q["reasoning"]} for q_, q in zip(gold, mcq(vid, only))}
    v = {"type": "video", "uri": upload(vid), "mime_type": "video/mp4"}
    if res != "default": v["resolution"] = res
    rec = {"video_id": vid, "config": cfg, "model": MODELS[m], "resolution": res, "n_questions": len(qs), "only": only,
           "gold": gold, "qmeta": meta, "t_start": dt.datetime.now(dt.timezone.utc).isoformat(),
           "duration_s": ann[vid]["metadata"]["num_frames"] / ann[vid]["metadata"]["frame_rate"]}
    for attempt in range(5):
        t = time.time()
        try:
            r = c.decisions.create(model=MODELS[m], input=[v], questions=qs)
            rec.update(ok=True, status=200, latency_ms=round((time.time() - t) * 1000, 1), attempt=attempt + 1,
                       usage=r.usage.model_dump(exclude_none=True) if r.usage else None,
                       answers={k: {"choice": x.choice, "confidence": x.confidence, "probabilities": x.probabilities}
                                for k, x in r.answers.items()})
            break
        except Exception as e:
            code = getattr(e, "status_code", None) or getattr(e, "code", None)
            rec.update(ok=False, status=code, error=str(e)[:500], attempt=attempt + 1)
            if code == 400: break
            time.sleep(min(60, 4 * 2 ** attempt))
    with lock:
        with open(rec_f, "a") as f: f.write(json.dumps(rec) + "\n")
    return rec["ok"]

if a.alone:
    jobs = [(v, cfg, q["id"]) for v in vids for cfg in a.configs.split(",") for q in ann[v]["mc_question"]]
else:
    jobs = [(v, cfg, None) for v in vids for cfg in a.configs.split(",")]
jobs = [j for j in jobs if j not in done]
print(len(jobs), "calls to go", flush=True)
if jobs:  # provenance of this process (runs before 2026-12-13 evening have none; docs/results.md section A)
    with open(out / "video.meta.jsonl", "a") as f: f.write(json.dumps(harness.meta({"argv": sys.argv[1:]})) + "\n")
with ThreadPoolExecutor(a.workers) as ex:
    for i, ok in enumerate(ex.map(lambda j: call(*j), jobs)):
        if i % 50 == 0: print(i, ok, flush=True)
print("done", flush=True)
