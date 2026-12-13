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

Needs a Gemini API key with access to the Decisions API (Decision 2 is pre-release; set
`DECISION_MODEL` to a Decision 1 model name to run the same code on Decision 1), Python 3.11,
[uv](https://docs.astral.sh/uv/) and ffmpeg. All work runs on a laptop CPU; the clips are cut
locally (about 40 minutes for 700 clips).

```bash
git clone https://github.com/bzantium/gemini-decision-2-label-review && cd gemini-decision-2-label-review
source scripts/env.sh && uv sync                  # venv and caches stay in .cache/
export GEMINI_API_KEY=...
uv run python bench/h1m.py build                  # sample 200 + 500 segments, write the label variants
uv run python bench/h1m.py clips                  # cut the 720p clips into .cache/clips/
RUN_TAG=label-2026-12-13 STAGE=design bash scripts/run_labels.sh              # E1 whole-label, E2 per-clause
RUN_TAG=label-2026-12-13 STAGE=rest DESIGN=whole bash scripts/run_labels.sh   # E2b text only, E3 Decision 1 and low resolution, E5 repeats, E6 real labels
RUN_TAG=label-check-2026-12-13 STAGE=check bash scripts/run_labels.sh         # E1h clean-commit rerun, E5b fresh uploads
uv run python analysis/labels.py results/raw/label-2026-12-13 results/raw/label-check-2026-12-13   # tables into docs/results.md
uv run python analysis/plots.py                   # the post's figures in docs/figures/
uv run python analysis/cover.py                   # the cover candidates (docs/figures/covers.png)
```

Where each number in the post comes from (all tables in [docs/results.md](docs/results.md)):

| post | table | run |
|---|---|---|
| AUROC 0.82; at 0.5, 84% of wrong and 41% of real labels flagged; 54% caught at the bar | `lr_headline` | E1 |
| both bars near 0.85, set on 100 real labels each | `lr_bars` | E1 |
| catch per kind with the clip and from the text alone (69/9, 65/41, 52/34, 29/26) | `lr_headline`, `lr_types`, `lr_type_overlap` | E1, E2b |
| per-clause question 0.77 | `lr_headline`, `lr_paired` | E2 |
| shirt example scores (0.07, 0.97, 0.87, 0.87, 0.24) | `results/raw/label-2026-12-13/E1.jsonl`, segment `17742690-e195-s51` | E1 |
| about 0.8 s per call at the median | `lr_cost` | E1 |
| identical on repeat calls | `lr_repeat` | E5, E5b, E1h |
| some broken labels still true of the clip | `lr_e0` | E0 (`bench/e0_sheets.py`, a model-assisted check of frame strips, not a human review) |
| 67 of 500 real labels flagged (13%) | `lr_audit` | E6 |
| 200 segments from 29 batches, most from one vendor | `lr_dataset` | `bench/h1m.py build` |

The example frames come from `uv run python analysis/example_frames.py`. The repo also holds
checks the post leaves out: Decision 1 at high resolution (AUROC 0.735, table above), low vs high
resolution on 30 segments (`lr_paired`), the reason question (`lr_reasons`), clause counts
(`lr_clauses`, `lr_clause_flags`), and Perception Test multiple-choice QA (section A).

The Perception Test check: `uv run python bench_video/fetch.py` downloads the 150 validation
videos, `uv run python bench_video/run.py --tag video-2026-12-13 --configs d2:low,d2:medium,d2:high,d1:default,d1:high`
runs them, and `uv run python bench_video/analyze.py video-2026-12-13` prints section A.

## Development

`uv run pytest` runs the analysis and pipeline tests on fixture records (no API calls).

## Acknowledgments

Run with pre-release access to Gemini Decision 2 from Google. The Human-1M labels and clips are
NVIDIA's; the pairwise-judge harness comes from my
[Decision 1 repo](https://github.com/bzantium/gemini-decision-judge).

## References

- [The blog post](https://bzantium.github.io/posts/gemini-decision-2-label-review/)
- [NVIDIA PhysicalAI-Human-1M-100K](https://huggingface.co/datasets/nvidia/PhysicalAI-Human-1M-100K) (CC BY 4.0; not in this repo)
- [Perception Test](https://github.com/google-deepmind/perception_test) (CC BY 4.0; not in this repo)
- [Gemini Decisions API](https://blog.google/innovation-and-ai/technology/developers-tools/gemini-decisions-api/)
- [google-genai](https://pypi.org/project/google-genai/) 3.9.0

## License

MIT
