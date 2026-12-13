# Experiment plan

Data: Human-1M T2 segments, 1-10 s, from 30 batches (different vendors), seed 20261213. Clips cut at 720p with ffmpeg from the remote shard videos (main_left camera). A label variant set per segment: true, hand (swap left/right/both in one clause), action (swap the verb with another verb from the same episode), object (swap the object with another object from the same episode), absent (label of a non-adjacent segment of the same episode with no shared clause). One call per (segment, variant, config): a reviewer sees one label per clip.

| id | question (hypothesis) | serves | where | thread | setup | metric | repeats | est. calls | status |
|---|---|---|---|---|---|---|---:|---:|---|
| E1 | naive whole-label question | "The reviewer that doubted everything" | body | T1 | 200 segments x 5 variants, d2:high; Q "is the label fully correct?" + reason | AUROC, flag rate at 0.5, reason accuracy | 1 | 1,000 | done (label-2026-12-13) |
| E2 | H4 per-clause questions | "Ask about each clause" + main figure | body | T1 | same clips; one choice question per clause ("does this happen?"), label score = min clause prob; plus reason question | AUROC vs E1 (paired clip bootstrap), catch rate by type at 90% true-pass | 1 | 1,000 | done: H4 false, whole-label chosen |
| E2b | label-only control | one sentence (how much needs the video) | repo | T1 | chosen design, same 200 x 5 variants, no video input, d2:high | AUROC and catch rate by type vs E2 | 1 | 1,000 | done (whole) |
| E3 | H1 D2 vs D1 (+ resolution note) | comparison section | body | T1 | chosen design (picked on D2 data, said so): d1:high on all 200 x 5 (pair with d2:high); d2:low and d1:default on 30 segments x 5 | paired AUROC diff CI, catch rate, tokens, latency | 1 | 1,300 | done (whole) |
| E4 | H2/H3 error types and reasons | "What it catches" | body | T1 | records of the chosen design (E1) | catch rate per type, reason confusion matrix | - | 0 | done |
| E5 | determinism / noise floor | how-it-was-measured note | repo | T1 | repeat 30 segments x 5 variants on d2:high (D1 determinism cited from earlier runs) | bitwise equality | 1 | 150 | done |
| E6 | real-label audit | "A reviewer in the loop" | body | T2 | 500 more segments, true labels only, d2:high chosen design; at the fixed threshold, up to 80 flagged + as many unflagged (journal 2026-12-13; 67 + 67 because 67 were flagged), shuffled, judged blind by the owner on tools/judge_ui | real-error rate per group (Wilson CI), examples | 1 | 500 | model calls and manifest done; owner verdicts pending |
| E0 | corruption validity | how-it-was-measured note | repo | T1 | exclusion rule; 20 per type audited from frame strips before E1 | invalid rate per type; segments with no hand word | - | 0 | done (agent, 20 segments x 4 types) |
| E7 | Perception Test MCQ (done) | one sentence | repo | T0 | video-2026-12-13 | accuracy | - | 0 | done |

## Decision rules

- All of a variant's questions (whole-label or per-clause, plus the reason) go in one call; calls = segments x variants.
- Corruptions: a swapped verb or object must not appear in the segment's own label or its adjacent segments; absent donor = non-adjacent segment of the same episode with the same clause count and no shared clause.
- Thresholds are cross-fitted (2-fold over segments) on true labels; per-type differences get clip-bootstrap CIs and H2 is called per pair only when the CI excludes 0.

- Threshold for "flag" is set on true labels only (90% of true labels pass), never on corrupted ones; catch rates are reported at that threshold.
- H4: per-clause is the main design if its AUROC is higher with a paired CI excluding 0; otherwise the post uses the whole-label question with a tuned threshold and says per-clause didn't help.
- E6 verdicts come from the owner only (Gate A, option A): the agent runs the model calls, picks the 40 flagged + 40 unflagged clips, and builds a blind judging page (shuffled, no model score or group shown); each verdict is "real error", "label fine", or "unclear". Verdicts stay pending until the owner judges; the agent never judges in the owner's place, and the post states no E6 result until then.

Compute: about 3,800 Decision 2 calls (free) and 1,150 Decision 1 calls (billed, about USD 1). Cap: none (owner, Gate A 2026-12-13); runs far beyond this plan are journaled with why. Clip cutting on local CPU; frame-strip audit for E0 by the agent; E6 verdicts by the owner.
