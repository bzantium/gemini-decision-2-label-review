# Experiment plan

All Decision 2 calls are free during the program; Decision 1 calls are billed (cheap). Run tags in results/raw/.

| id | question (hypothesis) | serves | where | thread | setup | metric | repeats | est. calls | status |
|---|---|---|---|---|---|---|---:|---:|---|
| E1 | H1 accuracy D2 vs D1 | "Decision 2 sees more" + main figure | body | T1 | 150 Perception Test val clips (seed 20261213), 528 MCQ; d2 low/medium/high, d1 default/high; one call per clip, all questions | accuracy, paired diff + clip-bootstrap CI, by area | 1 (deterministic, see E5) | 750 | done (video-2026-12-13) |
| E2 | H2 confidence gate | "Confidence you can gate on" | body | T1 | same records as E1 | risk-coverage curve with clip-bootstrap CI; coverage at matched accuracy 0.95; t=0.9 as the example; chance and human lines | - | 0 | analysis open |
| E3 | H3 resolution | "Resolution" section | body | T1 | same records; tokens and latency per call | accuracy, tokens, latency p50/p90 | - | 0 | done |
| E4 | H4 batching on video | batching section (title after the run) | body | T2 | d2:high, each of the 528 questions asked alone (150 clips); d1:high alone on the 30 E5 clips; pair with E1 batched on (video_id, q) | flipped choices, abs prob change, accuracy diff (clip-bootstrap CI), input tokens and latency per question | 1 | 633 | open |
| E5 | determinism (noise floor for E4) | how-it-was-measured note | repo | T2 | rerun d2:high and d1:high batched on the first 30 clips; widen to 150 if D2 differs | bitwise equality, flip rate | 1 | 60 | open |
| E6 | skeptic baseline (recommend park): prompted generative Gemini on the same MCQ | one sentence + repo table | repo | T3 | Gemini 3.5 Flash-Lite with the same clips and options, answer letter + logprobs if available | accuracy | 1 | 150 | needs approval (paid) |
| E7 | judge rerun (text) D2 vs D1 | one paragraph in H4 section | repo | T2 | HelpSteer3 1,000 pairs both orders; E5 independence | accuracy, Brier, order flips, independence | - | 0 | done (d2/d1-2026-12-13) |

## Decision rules

- **Labelable (P1-1):** Decision 2 is "good enough to label" if, at some confidence threshold, accuracy on the kept answers reaches the Perception Test paper's human MCQ accuracy (verify the figure in the paper) while keeping at least half of the answers. Chance is 1/3.
- **H4 (P1-2):** if batched accuracy is no lower than alone (paired clip-bootstrap CI includes 0 or is positive), keep "one call per clip" and give its token saving. If lower, recommend one call per question. If only probabilities move, report that and keep the advice.

Compute: about 700 new calls (E4 633, E5 60), about 130 of them Decision 1 (billed, cents). Cap proposal: 2,000 Decision 2 calls (free) and 500 Decision 1 calls. E6 only if the owner approves (at most USD 5).
