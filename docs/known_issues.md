# Known issues

Limits a reader rerunning this repo will meet, with where each one is recorded.

- **Early-access model id.** Decision 2 ran as `gemini-decision-2-eap` before launch; the code now
  defaults to the released `gemini-decision-2` (`MODELS` in `bench/label_review.py`,
  `bench_video/run.py`), and the raw records keep the id that ran. `DECISION_MODEL` replaces the `d2` id in `bench/label_review.py`,
  `bench_video/run.py` and `bench/post_snippet.py` (and sets the judge model of `bench/run.py`), so without access a Decision 1
  name, or the `d1` configs, run the same code on Decision 1.
- **Video resolution.** `resolution: "ultra_high"` on video returns 400 ("not supported for video
  content", one-call probe `results/raw/vprobe-ultra-2026-12-13/video.jsonl`), and `medium` gave the same tokens and bitwise the same probabilities as `low` on all
  150 Perception Test videos (`docs/results.md` section A).
- **One vendor, mostly.** The 200 main segments come from 29 batches; 171 of the segments are from one vendor
  (`lr_dataset`). The batch-cluster intervals account for batches, not for other vendors' label styles.
- **Questions per call.** Every label run asked two questions in one call (`label_ok` and `reason`).
  The post's block asks one; on the shirt clip both give the same probability
  (`results/raw/snippet-2026-12-13/`), but other clips were not checked, and Decision 2's answer
  can move when other questions share a call (section D, E5). Set a bar with the questions you run.
- **Real-label verdicts pending.** E6 flags 67 of 500 real labels; whether they are wrong waits for
  the owner's blind verdicts (`tools/judge_ui`, `docs/notes.md`).
- **Rebuilding the segment set.** `bench/h1m.py fetch` then `build` needs the Human-1M bucket online;
  `build` writes to `.cache/data/h1m/rebuild/` and says whether it matches the committed
  `data/h1m/segments.jsonl` (it did on 2026-12-13). One audit segment (`220e4ed9-e510-s5`) has the
  same text for its object and absent variants; audit segments use only the true label.
- **Python version.** `pyproject.toml` allows 3.11+, but every recorded run used 3.15.2
  (`results/env.tsv`); other versions are untested.
- **API key fallback.** `scripts/run_labels.sh` and `scripts/run_d.sh` read `GEMINI_API_KEY` from
  `~/.zshrc` when it is unset; export it yourself on other shells.
- **Older runs without full provenance.** The Perception Test run and the pairwise-judge runs
  (sections A and D) predate the provenance in `results/env.tsv`; `docs/results.md` says what each
  one recorded.
