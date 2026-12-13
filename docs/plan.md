# Experiment plan

Data: Human-1M T2 segments, 1-10 s, from 30 batches (different vendors), seed 20261213. Clips cut at 720p with ffmpeg from the remote shard videos (main_left camera). A label variant set per segment: true, hand (swap left/right/both in one clause), action (swap the verb with another verb from the same episode), object (swap the object with another object from the same episode), absent (label of a non-adjacent segment of the same episode with no shared clause). One call per (segment, variant, config): a reviewer sees one label per clip.

| id | question (hypothesis) | serves | where | thread | setup | metric | repeats | est. calls | status |
|---|---|---|---|---|---|---|---:|---:|---|
| E1 | naive whole-label question | "The reviewer that doubted everything" | body | T1 | 200 segments x 5 variants, d2:high; Q "is the label fully correct?" + reason | AUROC, flag rate at 0.5, reason accuracy | 1 | 1,000 | open |
| E2 | H4 per-clause questions | "Ask about each clause" + main figure | body | T1 | same clips; one choice question per clause ("does this happen?"), label score = min clause prob; plus reason question | AUROC vs E1 (paired clip bootstrap), catch rate by type at 90% true-pass | 1 | 1,000 | open |
| E3 | H1 D2 vs D1, H5 resolution | comparison section | body | T1 | better design of E1/E2 on d2:low and d1:default | AUROC diff CI, catch rate, tokens, latency | 1 | 2,000 | open |
| E4 | H2/H3 error types and reasons | "What it catches" | body | T1 | records of E2 | catch rate per type, reason confusion matrix | - | 0 | open |
| E5 | determinism / noise floor | how-it-was-measured note | repo | T1 | repeat 30 segments x 5 variants on d2:high and d1 | bitwise equality | 1 | 300 | open |
| E6 | real-label audit | "A reviewer in the loop" | body | T2 | 500 more segments, true labels only, d2:high best design; inspect the 30 most-doubted by frame strips | share judged real errors (with examples) | 1 | 500 | open |
| E7 | Perception Test MCQ (done) | one sentence | repo | T0 | video-2026-12-13 | accuracy | - | 0 | done |

## Decision rules

- Threshold for "flag" is set on true labels only (90% of true labels pass), never on corrupted ones; catch rates are reported at that threshold.
- H4: per-clause is the main design if its AUROC is higher with a paired CI excluding 0; otherwise the post uses the whole-label question with a tuned threshold and says per-clause didn't help.
- E6 judgments are made from frame strips by me and listed with each clip id so the owner can check; each verdict is "real error", "label fine", or "unclear".

Compute: about 4,800 calls, of which about 1,150 Decision 1 (billed, about USD 1). Cap proposal: 8,000 Decision 2 calls (free) and 2,000 Decision 1 calls; clip cutting is local CPU.
