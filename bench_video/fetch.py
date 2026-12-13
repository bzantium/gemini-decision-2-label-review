"""Fetch a fixed random subset of Perception Test validation videos (CC-BY 4.0) by HTTP range
reads into the 75 GB zip, so only the chosen files are downloaded."""
import json, random, sys
from pathlib import Path
from remotezip import RemoteZip
ROOT = Path(__file__).resolve().parents[1]
D = ROOT / ".cache/data/ptest"
URL = "https://storage.googleapis.com/dm-perception-test/zip_data/valid_videos.zip"
SEED, N = 20261213, int(sys.argv[1]) if len(sys.argv) > 1 else 150
ann = json.load(open(D / "mc_question_valid.json"))
ids = sorted(k for k, v in ann.items() if v["mc_question"])
pick = random.Random(SEED).sample(ids, N)
(D / "subset.json").write_text(json.dumps(pick))
out = D / "valid"; out.mkdir(exist_ok=True)
with RemoteZip(URL) as z:
    for i, vid in enumerate(pick):
        dst = out / f"{vid}.mp4"
        if dst.exists():
            continue
        dst.write_bytes(z.read(f"videos/{vid}.mp4"))
        if i % 25 == 0:
            print(i, vid, flush=True)
print("done", len(pick), sum(len(ann[v]["mc_question"]) for v in pick), "questions")
