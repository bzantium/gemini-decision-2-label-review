# Experiment plan

All Decision 2 calls are free during the program; Decision 1 calls are billed (cheap). Run tags in results/raw/.

| id | question (hypothesis) | serves | where | thread | setup | metric | repeats | est. calls | status |
|---|---|---|---|---|---|---|---:|---:|---|
| E1 | H1 accuracy D2 vs D1 | "Decision 2 sees more" + main figure | body | T1 | 150 Perception Test val clips (seed 20261213), 528 MCQ; d2 low/medium/high, d1 default/high; one call per clip, all questions | accuracy, paired diff + clip-bootstrap CI, by area | 1 (deterministic, see E5) | 750 | done (video-2026-12-13) |
| E2 | H2 confidence gate | "Confidence you can gate on" | body | T1 | same records as E1 | ECE, Brier, kept fraction and accuracy vs threshold | - | 0 | done |
| E3 | H3 resolution | "Resolution" section | body | T1 | same records; tokens and latency per call | accuracy, tokens, latency p50/p90 | - | 0 | done |
| E4 | H4 batching on video | "Questions now talk to each other" | body | T2 | d2:high and d1:high, each of the 528 questions asked alone; compare with E1 batched | flipped choices, abs prob change, accuracy | 1 | 1,056 | open |
| E5 | determinism (noise floor for E4) | how-it-was-measured note | repo | T2 | rerun d2:high batched on 30 clips | bitwise equality | 1 | 30 | open |
| E6 | skeptic baseline: prompted generative Gemini on the same MCQ | one sentence + repo table | repo | T3 | Gemini 3.5 Flash-Lite with the same clips and options, answer letter + logprobs if available | accuracy | 1 | 150 | needs approval (paid) |
| E7 | judge rerun (text) D2 vs D1 | one paragraph in H4 section | repo | T2 | HelpSteer3 1,000 pairs both orders; E5 independence | accuracy, Brier, order flips, independence | - | 0 | done (d2/d1-2026-12-13) |

Compute: about 1,100 new calls (E4, E5), plus E6 if approved. Cap proposal: 3,000 Decision 2 calls (free) and 2,000 Decision 1 calls; E6 at most USD 5.
