"""Decision models as a first-pass reviewer of Human-1M T2 action labels.

One call per (segment, label variant, config): the clip (or no clip, for the label-only control)
plus the questions of one design, all in that call. One JSONL record per call, resumable; the
process's provenance goes to <exp>.meta.jsonl.

    python bench/label_review.py --tag <RUN_TAG> --exp E1 --design whole --configs d2:high
    python bench/label_review.py --tag <RUN_TAG> --exp E2 --design clause --configs d2:high
    python bench/label_review.py --tag <RUN_TAG> --exp E2b --design clause --configs d2:high --no-video
    python bench/label_review.py --tag <RUN_TAG> --exp E3 --design clause --configs d1:high
    python bench/label_review.py --tag <RUN_TAG> --exp E6 --design clause --split audit --variants true

Designs (docs/plan.md):
  whole   one question "is the label fully correct?" (yes/no) plus the reason question
  clause  one yes/no question per clause "does this happen in the clip?" plus the reason question
The reason question (hand, action, object, absent) is asked in every call; it is read only for
corrupted labels.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

os.environ.setdefault("BENCH_PACKAGES", "google-genai,numpy")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import h1m  # noqa: E402
import harness  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
# DECISION_MODEL overrides the "d2" model id (e.g. a Decision 1 name, or Decision 2's id after launch);
# every record keeps the model it called.
MODELS = {"d2": os.environ.get("DECISION_MODEL", "gemini-decision-2-eap"), "d1": "gemini-decision-1"}
UPLOADS = ROOT / ".cache/uploads.json"

YES_NO = {"yes": "It happens as described", "no": "It does not happen as described"}
REASONS = {
    "hand": "Wrong hand: the label names the left, right or both hands incorrectly",
    "action": "Wrong action: the verb does not match what the hands do",
    "object": "Wrong object: the object named is not the one being handled",
    "absent": "Absent: the described activity does not happen in this clip at all",
}
NO_VIDEO = ("The video clip is not available. Judge from the label text alone, as well as you can.")


def q_reason(label: str) -> dict:
    return {"type": "choice", "criteria": dict(REASONS), "instructions":
            f'An annotator labeled this first-person video clip with the action label: "{label}". '
            "Suppose the label contains a mistake. Which kind of mistake is it most likely to be?"}


def q_whole(label: str) -> dict:
    return {"type": "choice", "instructions":
            f'An annotator labeled this first-person video clip with the action label: "{label}". '
            "Is the label fully correct, with every clause matching the clip in action, object and hand?",
            "criteria": {"yes": "The whole label is correct", "no": "At least one part of the label is wrong"}}


def q_clause(clause: str) -> dict:
    return {"type": "choice", "criteria": dict(YES_NO), "instructions":
            f'Does this happen in the first-person video clip: "{clause}"? Answer yes only if the '
            "action, the object and the hand (left, right or both) all match what the clip shows."}


def questions(label: str, design: str) -> dict:
    if design == "whole":
        return {"label_ok": q_whole(label), "reason": q_reason(label)}
    qs = {f"c{k}": q_clause(c) for k, c in enumerate(h1m.clauses(label))}
    qs["reason"] = q_reason(label)
    return qs


class Uploader:
    def __init__(self, client, fresh: bool = False):
        self.c = client
        self.fresh = fresh  # E5b: upload again, ignore and don't touch the URI cache
        self.lock = threading.Lock()
        self.locks: dict[str, threading.Lock] = {}
        self.cache = json.loads(UPLOADS.read_text()) if UPLOADS.exists() else {}
        self.fresh_cache: dict[str, dict] = {}

    def uri(self, path: Path) -> str:
        key = str(path.relative_to(ROOT))
        with self.lock:
            lk = self.locks.setdefault(key, threading.Lock())
        with lk:
            u = self.fresh_cache.get(key) if self.fresh else self.cache.get(key)
            if u and time.time() - u["t"] < 40 * 3600:
                return u["uri"]
            for attempt in range(5):
                try:
                    f = self.c.files.upload(file=str(path))
                    while getattr(f.state, "name", str(f.state)) == "PROCESSING":
                        time.sleep(2)
                        f = self.c.files.get(name=f.name)
                    break
                except Exception:
                    if attempt == 4:
                        raise
                    time.sleep(5 * 2 ** attempt)
            with self.lock:
                if self.fresh:
                    self.fresh_cache[key] = {"uri": f.uri, "t": time.time()}
                else:
                    self.cache[key] = {"uri": f.uri, "t": time.time()}
                    UPLOADS.write_text(json.dumps(self.cache))
            return f.uri


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True)
    ap.add_argument("--exp", required=True)
    ap.add_argument("--design", choices=["whole", "clause"], required=True)
    ap.add_argument("--configs", default="d2:high")
    ap.add_argument("--split", default="main")
    ap.add_argument("--n", type=int, default=0, help="first n segments of the split (0 = all)")
    ap.add_argument("--variants", default=",".join(h1m.VARIANTS))
    ap.add_argument("--no-video", action="store_true")
    ap.add_argument("--rep", type=int, default=0, help="repeat index (E5)")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--resume", action="store_true",
                    help="fill gaps in a run tag that already has records for this experiment (default: refuse)")
    ap.add_argument("--fresh-upload", action="store_true",
                    help="upload each clip again (new file URI) instead of reusing the cached one (E5b)")
    a = ap.parse_args()

    from google import genai
    client = genai.Client(http_options={"api_version": "v1beta"})
    up = Uploader(client, fresh=a.fresh_upload)
    segs = h1m.load(a.split)
    if a.n:
        segs = segs[: a.n]
    out = ROOT / "results/raw" / a.tag
    out.mkdir(parents=True, exist_ok=True)
    rec_f = out / f"{a.exp}.jsonl"
    if rec_f.exists() and rec_f.stat().st_size and not a.resume:
        sys.exit(f"{rec_f.relative_to(ROOT)} already has records. Pick a new --tag to rerun, or pass --resume to fill its gaps.")
    done = set()
    if rec_f.exists():
        for line in rec_f.read_text().splitlines():
            r = json.loads(line)
            if r.get("ok") or r.get("status") == 400:
                done.add(r["rid"])
    lock = threading.Lock()

    def call(seg, variant, cfg):
        m, res = cfg.split(":")
        rid = f"{a.exp}:{seg['seg_id']}:{variant}:{cfg}:{'nv' if a.no_video else 'v'}:{a.rep}"
        label = seg["variants"][variant]
        qs = questions(label, a.design)
        if a.no_video:
            inp = [{"type": "text", "text": NO_VIDEO}]
        else:
            v = {"type": "video", "uri": up.uri(h1m.clip_path(seg)), "mime_type": "video/mp4"}
            if res != "default":
                v["resolution"] = res
            inp = [v]
        rec = {"rid": rid, "exp": a.exp, "run_tag": a.tag, "seg_id": seg["seg_id"], "split": seg["split"],
               "batch": seg["batch"], "variant": variant, "label": label, "config": cfg, "model": MODELS[m],
               "resolution": res, "design": a.design, "video": not a.no_video, "rep": a.rep,
               "n_clauses": len(h1m.clauses(label)), "true_n_clauses": seg["n_clauses"],
               "duration_s": seg["duration"], "fresh_upload": a.fresh_upload, "t_start": dt.datetime.now(dt.timezone.utc).isoformat()}
        for attempt in range(6):
            t = time.time()
            try:
                r = client.decisions.create(model=MODELS[m], input=inp, questions=qs)
                rec.update(ok=True, status=200, latency_ms=round((time.time() - t) * 1000, 1), attempt=attempt + 1,
                           usage=r.usage.model_dump(exclude_none=True) if r.usage else None,
                           answers={k: {"choice": x.choice, "confidence": x.confidence,
                                        "probabilities": x.probabilities} for k, x in r.answers.items()})
                if set(rec["answers"]) != set(qs):
                    rec.update(ok=False, error=f"answers {sorted(rec['answers'])} != questions {sorted(qs)}")
                    continue
                break
            except Exception as e:  # noqa: BLE001
                code = getattr(e, "status_code", None) or getattr(e, "code", None)
                rec.update(ok=False, status=code, error=str(e)[:500], attempt=attempt + 1)
                if code == 400:
                    break
                time.sleep(min(60, 4 * 2 ** attempt))
        with lock:
            with open(rec_f, "a") as f:
                f.write(json.dumps(rec) + "\n")
        return rec["ok"]

    variants = a.variants.split(",")
    jobs = [(s, v, cfg) for s in segs for v in variants for cfg in a.configs.split(",")]
    jobs = [j for j in jobs if f"{a.exp}:{j[0]['seg_id']}:{j[1]}:{j[2]}:{'nv' if a.no_video else 'v'}:{a.rep}" not in done]
    print(a.exp, len(jobs), "calls to go", flush=True)
    if not jobs:
        return
    with open(out / f"{a.exp}.meta.jsonl", "a") as f:
        f.write(json.dumps(harness.meta({"argv": sys.argv[1:]})) + "\n")
    t0 = time.time()
    ok = 0
    with ThreadPoolExecutor(a.workers) as ex:
        for i, r in enumerate(ex.map(lambda j: call(*j), jobs)):
            ok += bool(r)
            if i % 100 == 0:
                print(i, ok, f"{time.time() - t0:.0f}s", flush=True)
    print("done", a.exp, ok, "/", len(jobs), f"{time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
