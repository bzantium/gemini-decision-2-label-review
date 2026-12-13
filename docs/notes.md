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
installed here. Four things need a look before the repo goes public:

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
