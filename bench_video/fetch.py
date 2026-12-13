"""Fetch a fixed random subset of Perception Test validation videos (CC-BY 4.0) by HTTP range
reads into the 75 GB zip, so only the chosen files are downloaded. Downloads the validation
multiple-choice annotations (mc_question_valid.json, about 200 KB zipped) first if they are missing.
  uv run python bench_video/fetch.py [N]"""
import hashlib, io, json, random, sys, urllib.request, zipfile
from pathlib import Path
from remotezip import RemoteZip
ROOT = Path(__file__).resolve().parents[1]
D = ROOT / ".cache/data/ptest"
URL = "https://storage.googleapis.com/dm-perception-test/zip_data/valid_videos.zip"
ANN_URL = "https://storage.googleapis.com/dm-perception-test/zip_data/mc_question_valid_annotations.zip"
ANN_SHA256 = "174d3fa7ffa0958ae1d61311f85747dd5d0a9ae3d1e21c504dd4a47e723f78c3"  # the file every run here used
SEED, N = 20261213, int(sys.argv[1]) if len(sys.argv) > 1 else 150
D.mkdir(parents=True, exist_ok=True)
if not (D / "mc_question_valid.json").exists():
    with urllib.request.urlopen(ANN_URL) as r:
        (D / "mc_question_valid.json").write_bytes(zipfile.ZipFile(io.BytesIO(r.read())).read("mc_question_valid.json"))
if hashlib.sha256((D / "mc_question_valid.json").read_bytes()).hexdigest() != ANN_SHA256:
    print("warning: mc_question_valid.json differs from the file the recorded runs used", flush=True)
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
