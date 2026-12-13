"""The post's code block, run once on the shirt clip, with its output kept as a raw record.

    uv run python bench/post_snippet.py --tag snippet-$(date +%F)

Asks `label_ok` alone (one question per call, unlike every other run, which also asks `reason`)
on segment 17742690-e195-s51's true label, at high resolution, exactly as the post's block does,
and writes one record to results/raw/<tag>/snippet.jsonl (provenance in snippet.meta.jsonl). Its own
run tag keeps it out of analysis/labels.py, which reads only two-question records.
Needs the clip from `bench/h1m.py clips` and GEMINI_API_KEY; DECISION_MODEL defaults to the
Decision 2 model of bench/label_review.py. A tag that already has a record is refused, so the
committed run (snippet-2026-12-13) is never appended to.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("BENCH_PACKAGES", "google-genai")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import h1m  # noqa: E402
import harness  # noqa: E402
from label_review import MODELS  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SEG = "17742690-e195-s51"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default=f"snippet-{dt.date.today().isoformat()}")
    a = ap.parse_args()
    from google import genai

    seg = next(s for s in h1m.load() if s["seg_id"] == SEG)
    label = seg["variants"]["true"]
    model = os.environ.get("DECISION_MODEL", MODELS["d2"])
    out = ROOT / "results/raw" / a.tag
    if (out / "snippet.jsonl").exists():
        sys.exit(f"{(out / 'snippet.jsonl').relative_to(ROOT)} already exists; pick a new --tag.")
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "snippet.meta.jsonl", "a") as f:
        f.write(json.dumps(harness.meta({"argv": sys.argv[1:]})) + "\n")

    # --- the post's block, unchanged except for the clip path and the label lookup ---
    client = genai.Client(http_options={"api_version": "v1beta"})
    f = client.files.upload(file=str(h1m.clip_path(seg)))
    while f.state.name == "PROCESSING":
        time.sleep(2)
        f = client.files.get(name=f.name)
    t = time.time()
    r = client.decisions.create(
        model=model,
        input=[{"type": "video", "uri": f.uri, "mime_type": "video/mp4", "resolution": "high"}],
        questions={
            "label_ok": {
                "type": "choice",
                "instructions": f'An annotator labeled this first-person video clip with the action label: "{label}". '
                                "Is the label fully correct, with every clause matching the clip in action, object and hand?",
                "criteria": {"yes": "The whole label is correct", "no": "At least one part of the label is wrong"},
            },
        },
    )
    latency = round((time.time() - t) * 1000, 1)
    p_no = r.answers["label_ok"].probabilities["no"]
    print(round(p_no, 3))
    # ---

    rec = {"exp": "snippet", "run_tag": a.tag, "seg_id": SEG, "variant": "true", "label": label, "model": model,
           "resolution": "high", "questions": ["label_ok"], "ok": True, "latency_ms": latency,
           "t_start": dt.datetime.now(dt.timezone.utc).isoformat(),
           "usage": r.usage.model_dump(exclude_none=True) if r.usage else None,
           "answers": {k: {"choice": x.choice, "confidence": x.confidence, "probabilities": x.probabilities}
                       for k, x in r.answers.items()},
           "printed": round(p_no, 3)}
    with open(out / "snippet.jsonl", "a") as fh:
        fh.write(json.dumps(rec) + "\n")


if __name__ == "__main__":
    main()
