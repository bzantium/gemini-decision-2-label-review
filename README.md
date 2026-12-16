# Gemini Decision 2 as a first-pass reviewer of egocentric action labels (NVIDIA Human-1M)

I asked Gemini Decision 2 whether the action labels of 200 NVIDIA Human-1M segments match their
clips, next to four broken copies of each label. Ranked by P("not fully correct"), wrong labels
come first (AUROC about 0.82); with the bar set where 9 in 10 correct labels pass, it flags 54% of
the wrong ones, but only 29% of wrong verbs, about as many as it flags from the label text alone.
The story is in [the blog post](https://bzantium.github.io/posts/gemini-decision-2-label-review/).
This is the code behind the post's numbers, not a labeling tool.

## Results at a glance

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/figures/catch_by_type-dark.png"><img alt="Share of wrong labels flagged at the 9-in-10 bar: not in the clip 69% with the clip vs 9% from the text alone, wrong hand 65% vs 41%, wrong object 52% vs 34%, wrong verb 29% vs 26%." src="docs/figures/catch_by_type.png"></picture>

Share of wrong labels flagged per kind of mistake, with the clip and from the label text alone,
at the bar where 90% of real labels pass (cross-fit over two halves of the segments). Decision 2
at high video resolution, one call per clip and label.

| reviewer | AUROC | real labels flagged | wrong labels flagged |
|---|---:|---:|---:|
| **Decision 2, high resolution** | **0.819** | 10.5% | **53.5%** |
| Decision 2, label text only | 0.641 | 10.5% | 27.4% |
| Decision 1, high resolution | 0.735 | 13.5% | 35.7% |

200 segments, 1,000 labels per row; intervals resample whole Human-1M batches. Every number, with
the run it came from, is in [docs/results.md](docs/results.md) (section L).

## Reproduce

Needs a Gemini API key with access to the Decisions API (the runs used the early-access id `gemini-decision-2-eap`; the code
now defaults to the released `gemini-decision-2`, and `DECISION_MODEL` replaces the id in every runner, so a Decision 1 name runs the same code on Decision 1, and
each record keeps the id it called), Python 3.11 or
later (every recorded run used 3.15.2, `results/env.tsv`),
[uv](https://docs.astral.sh/uv/) and ffmpeg. All work runs on a laptop CPU; the clips are cut
locally (about 40 minutes for 700 clips).

```bash
git clone https://github.com/bzantium/gemini-decision-2-label-review && cd gemini-decision-2-label-review
source scripts/env.sh && uv sync                  # venv and caches stay in .cache/
export GEMINI_API_KEY=...
uv run python bench/h1m.py fetch                  # optional: subtasks.parquet of the 80 pool batches into .cache/
uv run python bench/h1m.py build                  # optional: rebuild the segments and label variants, check them
                                                  #   against the committed data/h1m/segments.jsonl (--write replaces it)
uv run python bench/h1m.py clips                  # cut the 720p clips into .cache/clips/

# smoke test, 10 calls: E1 on the first 2 segments under a new tag, compared call by call with the committed E1
uv run python bench/label_review.py --tag smoke-$(date +%F) --exp E1 --design whole --configs d2:high --n 2
uv run python analysis/compare_runs.py results/raw/smoke-$(date +%F)/E1.jsonl results/raw/label-2026-12-13/E1.jsonl

# the full rerun under new tags (about 5,000 calls)
export RUN_TAG=label-$(date +%F) CHECK_TAG=label-check-$(date +%F)
STAGE=design bash scripts/run_labels.sh                                       # E1 whole-label, E2 per-clause
STAGE=rest DESIGN=whole bash scripts/run_labels.sh                            # E2b text only, E3 Decision 1 and low resolution, E5 repeats, E6 real labels
RUN_TAG=$CHECK_TAG BASE_TAG=$RUN_TAG STAGE=check bash scripts/run_labels.sh   # E1h rerun of E1, E5b fresh uploads
uv run python bench/post_snippet.py --tag snippet-$(date +%F)                 # the post's code block on the shirt clip (one call)
uv run python analysis/labels.py results/raw/$RUN_TAG results/raw/$CHECK_TAG  # tables into docs/results.md, results/*.tsv
LABEL_RUN=$RUN_TAG uv run python analysis/plots.py                            # the post's figures in docs/figures/
LABEL_RUN=$RUN_TAG uv run python analysis/cover.py                            # the cover candidates (docs/figures/covers.png)
```

The committed runs are label-2026-12-13, label-check-2026-12-13 and snippet-2026-12-13. The
runners refuse a tag that already has records, so a rerun never mixes with them; `RESUME=1` (or
`--resume`) fills the gaps of an interrupted tag, and on a committed tag it makes no calls. To only
regenerate the tables and figures from the committed records, run `analysis/labels.py` on the two
committed folders and `plots.py`, `cover.py` without `LABEL_RUN`.

Where each number in the post comes from (all tables in [docs/results.md](docs/results.md)):

| post | table | run |
|---|---|---|
| AUROC 0.82; at 0.5, 84% of wrong and 41% of real labels flagged; 54% caught at the bar | `lr_headline` | E1 |
| both bars near 0.85, set on 100 real labels each | `lr_bars` | E1 |
| catch per kind with the clip and from the text alone (69/9, 65/41, 52/34, 29/26) | `lr_headline`, `lr_types`, `lr_type_overlap` | E1, E2b |
| per-clause question 0.77 | `lr_headline`, `lr_paired` | E2 |
| shirt example scores (0.07, 0.97, 0.87, 0.87, 0.24) | `results/raw/label-2026-12-13/E1.jsonl`, segment `17742690-e195-s51` | E1 |
| the code block prints 0.069 on the shirt clip | `results/raw/snippet-2026-12-13/snippet.jsonl` | `bench/post_snippet.py` |
| median call 0.7 to 1.2 s across five runs | `lr_cost` | E1, E1h, E5, E5b, E6 (d2:high, whole label, with video) |
| identical on repeat calls | `lr_repeat` | E5, E5b, E1h |
| some broken labels still true of the clip | `lr_e0` | E0 (`bench/e0_sheets.py`, a model-assisted check of frame strips, not a human review) |
| 67 of 500 real labels flagged (13%) | `lr_audit` | E6 |
| blind check: 17 of 26 flagged and 3 of 24 passed labels wrong, intervals, Fisher p, reasons, about one in five real labels wrong | `results/human_judge/summary.json`, results E6 | `analysis/e6_human.py` |
| 200 segments from 29 batches, most from one vendor | `lr_dataset` | `data/h1m/segments.jsonl` (from `bench/h1m.py build`) |

The example frames come from `uv run python analysis/example_frames.py`. The repo also holds
checks the post leaves out: Decision 1 at high resolution (AUROC 0.735, table above), low vs high
resolution on 30 segments (`lr_paired`), the reason question (`lr_reasons`), clause counts
(`lr_clauses`, `lr_clause_flags`), Perception Test multiple-choice QA (section A), and the pairwise
judge on HelpSteer3 (section D, behind the post's line that a second question in the call can move
the answer).

The Perception Test check: `uv run python bench_video/fetch.py` downloads the validation
annotations and the 150 sampled videos (range reads into the 75 GB zip), `uv run python bench_video/run.py --tag video-$(date +%F) --configs d2:low,d2:medium,d2:high,d1:default,d1:high`
runs them (528 questions, 750 calls), and `uv run python bench_video/analyze.py video-$(date +%F)`
prints section A (`video-2026-12-13` is the committed run).

The pairwise judge check: fetch HelpSteer3 validation with
`mkdir -p .cache/data/helpsteer3 && curl -L -o .cache/data/helpsteer3/preference_validation.jsonl.gz https://huggingface.co/datasets/nvidia/HelpSteer3/resolve/main/preference/validation.jsonl.gz`,
run `MODEL=<model id> TAG=<new tag> bash scripts/run_d.sh` per model (E1: 1,000 pairs in both
orders, E5: questions per call), and print section D with
`uv run python analysis/d_compare.py d2-2026-12-13 d1-2026-12-13 d1-2026-12-03` (your tags in
place of the committed ones).

## Known issues

The main ones: every run used the early-access endpoint before launch, so the released model may
score a little differently; video refuses
`ultra_high` and `medium` returns the same answers as `low`; the 200 segments are mostly one
vendor's labels; the real-label check is small (50 clips judged by one person). The full
list is in [docs/known_issues.md](docs/known_issues.md).

## Development

`uv run pytest` runs CPU tests with no API calls: the label variant builder and exclusion rule, the
committed segment set and the cross-fit bar (`tests/test_labels.py`), the timing harness and AUTO
tables, and the Decision 1 judge code carried over from the earlier repo. Four judge tests need
the HelpSteer3 file in `.cache/data/helpsteer3/` (the curl line above) and are skipped without it.

## Acknowledgments

Run with early access to Gemini Decision 2 through the Gemini API Early Access Program. The Human-1M labels and clips are
NVIDIA's; the pairwise-judge harness comes from my
[Decision 1 repo](https://github.com/bzantium/gemini-decision-judge).

## References

- [The blog post](https://bzantium.github.io/posts/gemini-decision-2-label-review/)
- [NVIDIA PhysicalAI-Human-1M-100K](https://huggingface.co/datasets/nvidia/PhysicalAI-Human-1M-100K) (CC BY 4.0). This repo carries, with attribution, the batch index and the 700 sampled segments' labels (`data/h1m/`) and a few frames (`docs/figures/example-shirt.jpg`, `results/probe/h1m_seg_strip.jpg`); the videos are not here.
- [Perception Test](https://github.com/google-deepmind/perception_test) (CC BY 4.0). The videos are not here; the raw records of section A (`results/raw/video-2026-12-13/`, `vsmoke-2026-12-13/`, `vprobe-ultra-2026-12-13/`) carry, with attribution, video ids, gold answer indices and question area and reasoning tags.
- [NVIDIA HelpSteer3](https://huggingface.co/datasets/nvidia/HelpSteer3) (CC BY 4.0), the 1,000 preference pairs of section D, loaded by `bench/data.py`; the pairs are not here, the raw records keep pair ids, domains and the human preference label, not the texts.
- [Pretendard](https://github.com/orioncactus/pretendard) (SIL OFL 1.1), the judging page's font in `tools/judge_ui/static/` with its license
- [Gemini Decisions API](https://blog.google/innovation-and-ai/technology/developers-tools/gemini-decisions-api/)
- [google-genai](https://pypi.org/project/google-genai/) 3.9.0

## License

MIT
