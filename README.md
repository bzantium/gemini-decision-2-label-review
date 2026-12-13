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
uv run python analysis/cover.py                   # the cover candidates
```

Where each number in the post comes from (all tables in [docs/results.md](docs/results.md)):

| post | table | run |
|---|---|---|
| AUROC 0.82, 41% of real labels at 0.5, bar near 0.85, 54% caught | `lr_headline` | E1 |
| catch rate per kind, text-only bars, verb overlap (58, 52, 26) | `lr_types`, `lr_type_overlap`, `lr_hand_kinds` | E1, E2b |
| per-clause question 0.77 | `lr_headline`, `lr_paired` | E2 |
| Decision 1: 0.74, 36%, 13.5% | `lr_headline`, `lr_paired` | E3 |
| low vs high resolution on 30 segments | `lr_paired` | E3 |
| reason question: 59%, 51% default, 62% verb, 74% hand | `lr_types`, `lr_reasons` | E1 |
| three-clause labels flagged 9 of 38 | `lr_clause_flags` | E1 |
| corruption audit (12 of 20 verb swaps unclear, 5 and 3 of 20 still true) | `lr_e0` | E0 (`bench/e0_sheets.py`, a model-assisted check of frame strips, not a human review) |
| identical on repeat calls | `lr_repeat` | E5, E5b, E1h |
| 67 of 500 real labels flagged | `lr_audit` | E6 |
| Perception Test: 85% vs 73%, high vs low | section A | `bench_video/` |

The Perception Test check: `uv run python bench_video/fetch.py` downloads the 150 validation
videos, `uv run python bench_video/run.py --tag video-2026-12-13 --configs d2:low,d2:medium,d2:high,d1:default,d1:high`
runs them, and `uv run python bench_video/analyze.py video-2026-12-13` prints section A.

## Development

`uv run pytest` runs the analysis and pipeline tests on fixture records (no API calls).

## Acknowledgments

Run with early access to Gemini Decision 2 from Google. The Human-1M labels and clips are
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
