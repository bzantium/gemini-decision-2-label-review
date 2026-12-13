# Notes

## Parked threads

- Judge (text) results and Perception Test MCQ: repo only (docs/results.md); Perception Test gets one sentence in the post, the judge none.
- PDF inputs, image resolution levels (ultra_high on images).

### Are the real labels the model flags actually wrong? (E6 verdicts, thread T2)

- **Seen so far:** at the E1 threshold the model flags 67 of 500 real Human-1M labels (13.4% [10.7, 16.7], results.md lr_audit); the blind manifest (67 flagged + 67 unflagged, shuffled) is in results/human_judge/ for tools/judge_ui.
- **Next experiment:** the owner judges the manifest; the first 80 clips of the shuffled order are enough (a prefix is a random subsample), the rest are optional (review E3-11).
- **Un-park when:** the owner has judged the manifest. Until then the post states only the model-side flag rate and one limit line (review E3-7).
- **Why parked:** needs the owner's verdicts, which the owner can't give yet (Gate A); the agent never judges in the owner's place.
- **Own post?** No; a follow-up section or update of this post.

## Before going public (from the Phase 4 secret check, 2026-12-13)

`bash scripts/check_secrets.sh` finds no key value: its hits are the README placeholder
(`GEMINI_API_KEY=...`), the env-read line in `scripts/run_labels.sh` and `scripts/run_d.sh`, the
brief's rule text, and a `token` variable in `bench/run.py` (quota parsing). gitleaks is not
installed here. Seven things need a look before the repo goes public (5-7 from review R5; the
secret check now also greps home paths and tailnet host names):

1. The pre-release model id appears in 29 tracked files (code `bench/label_review.py`,
   `bench_video/run.py`, `pyproject.toml`, every raw record and meta file, logs, reviews) and in
   history. If launch renames the model, swap the id in code and README and either keep the raw
   records as run (they are the provenance) or publish from a squashed history; owner's call.
2. The state files (brief, feedback, reviews) quote the program's confidentiality terms; the trim
   moves them to `archive/research-post/`, but they stay in history. Same decision as 1.
3. `results/human_judge/key.json` is the unblinding key for the E6 judging page (flagged vs
   unflagged per clip). Not a secret, but the owner should judge before opening it.
4. The env-read line in the run scripts names `~/.zshrc`; it only runs when `GEMINI_API_KEY` is
   unset, so it is harmless for readers, but it can go when the repo is public.
5. Absolute home paths (user name and project folder). The tree no longer has them outside the
   state files: `results/video-run.log` (a traceback with 38 venv and uv-python paths) was taken out
   of the tree in 969d0c3, but stays in history. Left in state files for the trim to move:
   `docs/journal.md` (worktree path), `docs/phase.md` (post-branch line), `docs/reviews/P1/` and
   `P2/workflow_output.txt` (6 lines each), `docs/reviews/D4/review.json` (1). Commits adding or
   removing them: a73afe5, 8242cf6, e229cd9, 1b63a71, 0c721b2, cd149f8, 60bc96c, c4a9278,
   969d0c3 (`bash scripts/check_secrets.sh` lists them). `docs/reviews/R5/review.json` was saved with
   `$HOME`, `<host>` and `<IP>` in place of the real values. `tests/test_pipeline.py` has a made-up `/home/someone/` path on
   purpose (the redaction test).
6. Tailnet host name and address. `tools/judge_ui` now binds 127.0.0.1 by default and prints no host
   name (969d0c3). Left for the trim: the preview URLs in `docs/journal.md` (cover-loop lines).
   In history: 183a97d, 6642f4c, f39b57e, 131aa20, 969d0c3.
7. History for 5 and 6 needs the same decision as 1 and 2: rewrite those files out, or publish from a
   squashed history. Owner's call.
8. Run `bash scripts/check_secrets.sh` again at the commit that goes public (after the trim and any
   rewrite); it writes `.cache/secret-scan.txt`, which the publish gate checks against HEAD (R6-6).

Also noted (review R5-12, low): two raw blobs in history are just over 5 MB
(`results/raw/d2-2026-12-13/E5.jsonl` 5.2 MB, `results/raw/d1-2026-12-03/E5.jsonl` 5.2 MB; `.git`
is 13 MB). Accepted as they are: they are the E5 records section D recomputes from.

## Trim candidates (from review R5)

- `bench/example.py`: the template's matmul workload; no test runs it since R5. Delete in the trim.
- `analysis/summary.py`, `bench/run.py`, `bench/judges.py`, `bench/data.py` and their tests: the
  Decision 1 judge pipeline. Section D's runs came from it, so keep or archive with the D records.
