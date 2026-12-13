"""Human-1M T2 label set: sample segments, build the label variants, cut the clips.

    python bench/h1m.py fetch     # download subtasks.parquet of the first 80 batches into .cache/data/h1m/sub/
    python bench/h1m.py build     # rebuild the 200 + 500 segments into .cache/data/h1m/rebuild/, compare
                                  # with the committed data/h1m/segments.jsonl (--write replaces it)
    python bench/h1m.py clips     # cut the 720p clips into .cache/clips/ (local CPU, ffmpeg)
    python bench/h1m.py strips    # frame strips for the corruption audit (E0)

Data: NVIDIA PhysicalAI-Human-1M-100K (CC BY 4.0), the public bucket
huggingface.co/buckets/nvidia/human-1m-100k-oss. Per batch, shard_00's subtasks.parquet holds the
T2 segments (episode, start, end, text) and meta/episodes the video file of each episode. Clips
stay in the gitignored .cache/ and are never committed. data/h1m/batches.json is the bucket's batch
index (vendor, date, hours per batch, 545 batches, saved 2026-12-13); the candidate pool is the
first 80 batch ids in sorted order (N_POOL), of which 77 carry T2 segments.

Variants per segment (one label per call):
  true    the segment's own label (every variant is written as its clauses joined by ", ", so
          punctuation never tells a corrupted label from a true one)
  hand    one clause with left/right/both swapped (both -> left or right)
  action  one clause's verb swapped for another verb of the same episode
  object  one clause's object swapped for another object of the same episode
  absent  the label of a non-adjacent segment of the same episode with the same clause count
Exclusion rule: a corrupted clause must not appear in the segment's own label or its adjacent
segments' labels; a swapped verb must not appear in them, and no word of a swapped object may
appear in them; an absent donor shares no clause, no (verb, object) pair and no object word with
the segment. Segments where any variant can't be built
are excluded and counted.
"""
from __future__ import annotations

import collections
import json
import random
import re
import subprocess
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / ".cache/data/h1m"
OUT = ROOT / "data/h1m"
CLIPS = ROOT / ".cache/clips/h1m"
BUCKET = ("https://huggingface.co/buckets/nvidia/human-1m-100k-oss/resolve/"
          "release-staging/oss_100k_v1/vendors")
SEED = 20261213
N_MAIN, N_AUDIT, N_BATCHES, N_POOL = 200, 500, 30, 80
MIN_S, MAX_S = 1.0, 10.0
VARIANTS = ["true", "hand", "action", "object", "absent"]

PARTICLES = {"up", "down", "off", "out", "over", "away", "back", "on", "open", "apart", "together",
             "aside", "in"}
STOP = {"with", "on", "in", "into", "onto", "from", "to", "under", "over", "between", "at", "off",
        "inside", "near", "against", "through", "using", "across", "around", "along", "toward",
        "towards", "for", "by", "out", "of", "and", "while", "onto", "above", "below", "behind",
        "beside", "next", "up", "down", "back", "away"}
DETS = {"the", "a", "an", "its", "his", "her", "their", "some"}
HAND_RE = re.compile(r"\b(left|right|both)\b(?=\s+hands?\b)", re.I)


def clauses(text: str) -> list[str]:
    out = []
    for c in text.strip().rstrip(".").split(","):
        c = re.sub(r"^\s*and\s+", "", c).strip()
        if c:
            out.append(c)
    return out


def parse(clause: str) -> tuple[str, str] | None:
    """(verb, object) of a T2 clause like "pick up box from table with right hand"."""
    w = clause.split()
    if len(w) < 2 or not w[0].isalpha():
        return None
    i = 1
    verb = w[0].lower()
    if len(w) > 2 and w[1].lower() in PARTICLES and w[2].lower() not in STOP | {"hand", "hands"}:
        verb += " " + w[1].lower()
        i = 2
    while i < len(w) and w[i].lower() in DETS:
        i += 1
    obj = []
    while i < len(w) and w[i].lower() not in STOP:
        obj.append(w[i])
        i += 1
    if not obj or obj[-1].lower() in {"hand", "hands"}:
        return None
    return verb, " ".join(obj)


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s.lower()).strip()


def swap_hand(clause: str, rng: random.Random) -> str | None:
    hits = list(HAND_RE.finditer(clause))
    if not hits:
        return None
    if any(h.group(1).lower() == "both" for h in hits):
        new = rng.choice(["left", "right"])
        out = HAND_RE.sub(lambda m: new if m.group(1).lower() == "both" else m.group(1), clause)
        return re.sub(r"\b(" + new + r")\s+hands\b", r"\1 hand", out)
    out = HAND_RE.sub(lambda m: {"left": "right", "right": "left"}[m.group(1).lower()], clause)
    return out


def replace_verb(clause: str, verb: str, new: str) -> str:
    n = len(verb.split())
    if clause[:1].isupper():  # keep the label's casing: no text cue
        new = new[:1].upper() + new[1:]
    return " ".join([new] + clause.split()[n:])


def replace_obj(clause: str, obj: str, new: str) -> str:
    return re.sub(r"\b" + re.escape(obj) + r"\b", new, clause, count=1)


def build_variants(seg_i: int, segs: list[dict], rng: random.Random) -> dict | None:
    """The four corruptions of segs[seg_i] under the exclusion rule, or None (with a reason)."""
    me = segs[seg_i]
    cl = clauses(me["text"])
    near = [segs[j] for j in (seg_i - 1, seg_i + 1) if 0 <= j < len(segs)]
    near_text = norm(" | ".join([me["text"]] + [s["text"] for s in near]))
    near_cl = {norm(c) for s in [me] + near for c in clauses(s["text"])}
    near_words = set(re.findall(r"[a-z]+", near_text))
    parsed = [parse(c) for c in cl]
    ep_verbs = sorted({p[0] for s in segs for c in clauses(s["text"]) if (p := parse(c))})
    ep_objs = sorted({p[1].lower() for s in segs for c in clauses(s["text"]) if (p := parse(c))})
    out, why = {"true": ", ".join(cl)}, None  # clause-joined, like the corruptions: no text cue

    def join(k, new):
        return ", ".join(cl[:k] + [new] + cl[k + 1:])

    # hand
    order = list(range(len(cl)))
    rng.shuffle(order)
    for k in order:
        new = swap_hand(cl[k], rng)
        if new and norm(new) not in near_cl:
            out["hand"] = join(k, new)
            out["hand_clause"] = k
            break
    # action
    rng.shuffle(order)
    near_verbs = {p[0] for s in [me] + near for c in clauses(s["text"]) if (p := parse(c))}
    for k in order:
        if not parsed[k]:
            continue
        cands = [v for v in ep_verbs if v not in near_verbs]
        if cands:
            new = replace_verb(cl[k], parsed[k][0], rng.choice(cands))
            if norm(new) not in near_cl:
                out["action"] = join(k, new)
                out["action_clause"] = k
                break
    # object
    rng.shuffle(order)
    for k in order:
        if not parsed[k]:
            continue
        cands = [o for o in ep_objs if not (set(o.split()) & near_words) and o not in {"hand", "hands"}]
        if cands:
            new = replace_obj(cl[k], parsed[k][1], rng.choice(cands))
            if norm(new) not in near_cl and new != cl[k]:
                out["object"] = join(k, new)
                out["object_clause"] = k
                break
    # absent
    my_cl = {norm(c) for c in cl}
    my_vo = {(p[0], p[1].lower()) for p in parsed if p}
    my_obj_words = {w for _, o in my_vo for w in o.split()}
    donors = []
    for j, s in enumerate(segs):
        if abs(j - seg_i) < 2:
            continue
        dcl = clauses(s["text"])
        if len(dcl) != len(cl) or my_cl & {norm(c) for c in dcl}:
            continue
        dvo = {(p[0], p[1].lower()) for c in dcl if (p := parse(c))}
        if dvo & my_vo or {w for _, o in dvo for w in o.split()} & my_obj_words:
            continue
        donors.append(j)
    if donors:
        j = rng.choice(donors)
        out["absent"] = ", ".join(clauses(segs[j]["text"]))
        out["absent_donor"] = segs[j]["seg_id"]
    missing = [v for v in VARIANTS if v not in out]
    if missing:
        return {"_missing": missing}
    return out


def _get(url: str, dest: Path) -> Path:
    if not dest.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        tmp = dest.with_suffix(".part")
        urllib.request.urlretrieve(url, tmp)
        tmp.rename(dest)
    return dest


def _batches() -> dict:
    return json.loads((OUT / "batches.json").read_text())


def fetch() -> None:
    """Per batch of the pool: shard_00's subtasks.parquet -> .cache/data/h1m/sub/<batch>.parquet."""
    batches = _batches()
    pool = sorted(batches)[:N_POOL]
    for b in pool:
        _get(f"{BUCKET}/{batches[b]['vendor_id']}/{b}/v0/shard_00/meta/chunk_000/subtasks.parquet",
             CACHE / "sub" / f"{b}.parquet")
    print("fetched", len(pool), "subtasks.parquet into", (CACHE / "sub").relative_to(ROOT))


def build(write: bool = False) -> None:
    rng = random.Random(SEED)
    batches = _batches()
    pool = sorted(batches)[:N_POOL]
    if not all((CACHE / "sub" / f"{b}.parquet").exists() for b in pool):
        sys.exit("missing .cache/data/h1m/sub/*.parquet: run `python bench/h1m.py fetch` first")
    with_t2 = []
    for f in [CACHE / "sub" / f"{b}.parquet" for b in pool]:
        rows = pq.read_table(f).to_pylist()
        if any(MIN_S <= r["timestamp_end"] - r["timestamp_start"] <= MAX_S for r in rows):
            with_t2.append(f.stem)
    by_vendor = collections.defaultdict(list)
    for b in with_t2:
        by_vendor[batches[b]["vendor_id"]].append(b)
    big = max(by_vendor, key=lambda v: len(by_vendor[v]))
    chosen = [b for v in sorted(by_vendor) if v != big for b in by_vendor[v]]
    chosen += rng.sample(sorted(by_vendor[big]), N_BATCHES - len(chosen))
    chosen.sort()
    stats = collections.Counter()
    pools = {}
    for b in chosen:
        vendor = batches[b]["vendor_id"]
        ep = pq.read_table(_get(f"{BUCKET}/{vendor}/{b}/v0/shard_00/meta/episodes/chunk-000/file-000.parquet",
                                CACHE / "ep" / f"{b}.parquet")).to_pylist()
        ep = {e["episode_index"]: e for e in ep}
        rows = pq.read_table(CACHE / "sub" / f"{b}.parquet").to_pylist()
        by_ep = collections.defaultdict(list)
        for r in rows:
            by_ep[r["episode_index"]].append(r)
        cands = []
        for e, rs in sorted(by_ep.items()):
            rs = sorted(rs, key=lambda r: r["timestamp_start"])
            segs = [{"seg_id": f"{b[6:14]}-e{e}-s{i}", "text": r["subtask"].strip(),
                     "start": r["timestamp_start"], "end": r["timestamp_end"]} for i, r in enumerate(rs)]
            if len(segs) < 4 or e not in ep:
                continue
            cam = next((k.split("/")[1] for k in ep[e] if k.startswith("videos/") and
                        k.endswith("/chunk_index") and ("main_left" in k or k.split("/")[1] == "observation.images.main")), None)
            if cam is None:
                stats["no_main_camera_episode"] += 1
                continue
            for i, s in enumerate(segs):
                dur = s["end"] - s["start"]
                if not MIN_S <= dur <= MAX_S:
                    continue
                stats["t2_segments_1_10s"] += 1
                cl = clauses(s["text"])
                if not 1 <= len(cl) <= 5 or s["text"][:1].isupper() and s["text"].split()[0] in {"The", "A", "This"}:
                    stats["excluded_format"] += 1
                    continue
                if not HAND_RE.search(s["text"]):
                    stats["excluded_no_hand_word"] += 1
                    continue
                v = build_variants(i, segs, random.Random(f"{SEED}-{s['seg_id']}"))
                if "_missing" in v:
                    for m in v["_missing"]:
                        stats[f"excluded_no_{m}"] += 1
                    stats["excluded_any_variant"] += 1
                    continue
                off = ep[e][f"videos/{cam}/from_timestamp"]
                video = (f"{BUCKET}/{vendor}/{b}/v0/shard_00/videos/{cam}/"
                         f"chunk-{ep[e][f'videos/{cam}/chunk_index']:03d}/file-{ep[e][f'videos/{cam}/file_index']:03d}.mp4")
                cands.append({**s, "batch": b, "vendor": vendor, "episode": e, "camera": cam,
                              "video": video, "video_offset": off, "duration": round(dur, 3),
                              "n_clauses": len(cl), "variants": {k: v[k] for k in VARIANTS},
                              "corrupted_clause": {k: v[f"{k}_clause"] for k in ("hand", "action", "object")},
                              "absent_donor": v["absent_donor"]})
        rng.shuffle(cands)
        # at most one segment per episode first, then fill
        seen, first, rest = set(), [], []
        for c in cands:
            (rest if c["episode"] in seen else first).append(c)
            seen.add(c["episode"])
        pools[b] = first + rest
        stats["usable_segments"] += len(cands)
    # round-robin over batches so every batch contributes
    picked = []
    order = list(chosen)
    while len(picked) < N_MAIN + N_AUDIT and any(pools.values()):
        for b in order:
            if pools[b] and len(picked) < N_MAIN + N_AUDIT:
                picked.append(pools[b].pop(0))
    rng.shuffle(picked)
    out = OUT if write else CACHE / "rebuild"
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "segments.jsonl", "w") as f:
        for k, s in enumerate(picked):
            s["split"] = "main" if k < N_MAIN else "audit"
            f.write(json.dumps(s) + "\n")
    meta = {"seed": SEED, "batches": chosen, "vendors": dict(collections.Counter(batches[b]["vendor_id"] for b in chosen)),
            "counts": dict(stats), "picked": len(picked),
            "per_batch_main": dict(collections.Counter(s["batch"] for s in picked[:N_MAIN]))}
    (out / "build.json").write_text(json.dumps(meta, indent=1))
    print(json.dumps({k: meta[k] for k in ("vendors", "counts", "picked")}, indent=1))
    if not write:
        same = all((out / n).read_bytes() == (OUT / n).read_bytes() for n in ("segments.jsonl", "build.json"))
        print(f"wrote {out.relative_to(ROOT)}; identical to the committed data/h1m/: {same}")


def load(split: str | None = None) -> list[dict]:
    rows = [json.loads(l) for l in (OUT / "segments.jsonl").read_text().splitlines()]
    return [r for r in rows if split is None or r["split"] == split]


def clip_path(seg: dict) -> Path:
    return CLIPS / f"{seg['seg_id']}.mp4"


def cut(seg: dict) -> str:
    p = clip_path(seg)
    if p.exists() and p.stat().st_size > 0:
        return "cached"
    p.parent.mkdir(parents=True, exist_ok=True)
    start = seg["video_offset"] + seg["start"]
    tmp = p.with_suffix(".part.mp4")
    for attempt in range(4):
        r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{start:.3f}", "-i", seg["video"],
                            "-t", f"{seg['duration']:.3f}", "-vf", "scale=-2:720", "-an", "-c:v", "libx264",
                            "-preset", "veryfast", "-crf", "23", "-threads", "2", str(tmp)],
                           capture_output=True, text=True)
        if r.returncode == 0 and tmp.exists() and tmp.stat().st_size > 0:
            tmp.rename(p)
            return "ok"
    return "failed: " + r.stderr[-300:]


def clips(split: str | None = None, workers: int = 3) -> None:
    segs = load(split)
    with ThreadPoolExecutor(workers) as ex:
        res = list(ex.map(cut, segs))
    print(collections.Counter(r.split(":")[0] for r in res))
    bad = [s["seg_id"] for s, r in zip(segs, res) if r.startswith("failed")]
    if bad:
        print("failed:", bad)


def strip(seg: dict, n: int = 6, cols: int = 0, h: int = 240) -> Path:
    """n evenly spaced frames of the clip in a grid (cols per row, default one row), h px high each."""
    cols = cols or n
    out = ROOT / ".cache/strips" / f"{seg['seg_id']}-{n}x{cols}-{h}.jpg"
    if out.exists():
        return out
    out.parent.mkdir(parents=True, exist_ok=True)
    fps = n / max(seg["duration"], 0.1)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(clip_path(seg)), "-vf",
                    f"fps={fps:.4f},scale=-2:{h},tile={cols}x{max(1, n // cols)}", "-frames:v", "1", str(out)], check=True)
    return out


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "build"
    if cmd == "fetch":
        fetch()
    elif cmd == "build":
        build(write="--write" in sys.argv[2:])
    elif cmd == "clips":
        clips(sys.argv[2] if len(sys.argv) > 2 else None)
    elif cmd == "strips":
        for s in load("main"):
            strip(s)
