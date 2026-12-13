# Blind judging page (E6)

The owner judges real Human-1M labels without seeing model scores. Agents prepare it; they never judge.

1. After E6's model calls and the threshold from E2: write `selection.jsonl` (80 flagged + 80 unflagged real labels, each with id, clip, label, group) and run `python3 tools/judge_ui/make_manifest.py selection.jsonl`.
2. When the owner asks: `python3 tools/judge_ui/server.py` serves http://127.0.0.1:8796/ on this machine; pass `--bind <address>` (or set `JUDGE_BIND`) to serve it on another interface you control.
3. Verdicts land in `results/human_judge/verdicts.jsonl` (last per id wins); `key.json` maps id to group for the analysis. The order is shuffled, so a partial run is a random subsample.
