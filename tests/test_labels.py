"""The label-review pipeline on CPU: variant builder and exclusion rule (bench/h1m.py), the
committed segment set, and the cross-fit bar (analysis/labels.py). No API calls."""
import json
import pathlib
import random
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "bench"))
sys.path.insert(0, str(ROOT / "analysis"))
import h1m  # noqa: E402
import labels as L  # noqa: E402

EPISODE = ["pick up cup with right hand, place cup on table with right hand",
           "open drawer with left hand, take spoon from drawer with left hand",
           "wipe table with cloth with right hand, fold cloth with both hands",
           "lift bottle with left hand, pour water into glass with left hand",
           "push chair with both hands, grab bag with right hand",
           "close lid with left hand, turn knob with right hand"]


def test_variants_follow_the_exclusion_rule():
    segs = [{"seg_id": f"s{i}", "text": t} for i, t in enumerate(EPISODE)]
    for i, me in enumerate(segs):
        v = h1m.build_variants(i, segs, random.Random(i))
        assert "_missing" not in v and set(h1m.VARIANTS) <= v.keys()
        near = [segs[j] for j in (i - 1, i, i + 1) if 0 <= j < len(segs)]
        near_cl = {h1m.norm(c) for s in near for c in h1m.clauses(s["text"])}
        near_verbs = {p[0] for s in near for c in h1m.clauses(s["text"]) if (p := h1m.parse(c))}
        cl = h1m.clauses(me["text"])
        for kind in ("hand", "action", "object"):
            new = h1m.clauses(v[kind])
            k = v[f"{kind}_clause"]
            assert new[:k] + new[k + 1:] == cl[:k] + cl[k + 1:]  # exactly one clause changed
            assert h1m.norm(new[k]) not in near_cl  # not true of the segment or its neighbours
        assert h1m.parse(h1m.clauses(v["action"])[v["action_clause"]])[0] not in near_verbs
        donor = int(v["absent_donor"][1:])
        assert abs(donor - i) >= 2 and len(h1m.clauses(v["absent"])) == len(cl)
        assert not {h1m.norm(c) for c in h1m.clauses(v["absent"])} & {h1m.norm(c) for c in cl}


def test_committed_segment_set():
    rows = [json.loads(line) for line in (ROOT / "data/h1m/segments.jsonl").read_text().splitlines()]
    assert len(rows) == 700 and sum(r["split"] == "main" for r in rows) == 200
    assert len({r["seg_id"] for r in rows}) == 700
    for r in rows:
        assert set(r["variants"]) == set(h1m.VARIANTS)
        assert r["variants"]["true"] not in [r["variants"][k] for k in h1m.VARIANTS[1:]]
        if r["split"] == "main":  # one audit segment (true label only is used there) has object == absent
            assert len(set(r["variants"].values())) == 5
        assert h1m.MIN_S <= r["duration"] <= h1m.MAX_S


def test_crossfit_bar_passes_nine_in_ten_true_labels():
    rng = np.random.default_rng(1)
    n = 400
    X = np.c_[rng.uniform(0, 0.5, n), rng.uniform(0.3, 1.0, (n, 4))]
    F = L.crossfit_flags(X)
    assert F.shape == X.shape
    assert abs(F[:, 0].mean() - (1 - L.PASS)) < 0.03  # about 10% of true labels flagged
    assert F[:, 1:].mean() > 0.8  # clearly separated wrong labels mostly flagged
    f = L.folds(n)
    for k in (0, 1):  # each fold's bar comes from the other fold only
        thr = np.quantile(X[f != k, 0], L.PASS)
        assert (F[f == k] == (X[f == k] > thr)).all()
