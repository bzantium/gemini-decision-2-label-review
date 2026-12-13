# Review E3 decisions (Phase 2 round 1, step exp-review-1)

- E3-1 (experiment, medium, repo): accepted as an analysis fix, no calls. Batch-cluster bootstrap added for headline and paired CIs; AUROC CI [0.782, 0.850] includes 0.80, so the post says "about 0.82"; the H1 rule (point estimate) still holds and the D2 vs D1 diff excludes 0 under clustering [-0.109, -0.059]. Vendor split 171/15/14 and 29 batches stated in results.md.
- E3-2 (text, medium, repo): accepted. lr_type_overlap and an action sentence in results.md (label text alone 52 vs video 58 of 200 verb swaps); the post sentence waits for the draft.
- E3-3 (text, medium, repo): accepted. lr_types gains "same reason on true labels" and "lift over default"; H3 per-type note and the failed object part stated in results.md. The pre-registered H3 text stays as written (with an outcome note in the brief); the why section must not claim it explains verb errors.
- E3-4 (code, medium, repo): fixed. Harness counts untracked bench/ files as dirty and records code_hash; labels.py writes results/env.tsv; results.md names 8bc024b. Check run E1h (150 free calls) at clean commit 758beb6: 150/150 bitwise identical to E1, so the prompts behind the headline are the committed ones.
- E3-5 (code, medium, repo): fixed. AUTO lr_hand_kinds and lr_clause_flags from the cross-fit flags (73/121, 9/79; 4/48, 8/114, 9/38); hand-typed prose replaced.
- E3-6 (scope, medium, body): accepted. E2 becomes one sentence (where repo); the 700-word section is "Set the bar on true labels" with the E1 catch-by-type figure (brief.md, plan.md). This was the only medium body gap; it is closed.
- E3-7 (scope, low, repo): accepted. E6 verdicts parked in notes.md with the un-park condition (the owner judges); the post keeps the model-side flag rate and one limit line.
- E3-8 (experiment, low, repo): run as a cheap check (150 free calls, passes "would the post change": it sets the wording of the measurement note). E5b with freshly uploaded clips: 150/150 identical at E1's latency, so not a URI cache. The premise was partly off: the text judge's "same request again" is also 0.000; its nonzero rows are batched questions.
- E3-9 (code, low, repo): fixed (DESIGN=whole, H4 note).
- E3-10 (code, low, repo): fixed. Command stated, d_compare.py prints rounded tables with named E5 conditions; stays a pasted repo-only section.
- E3-11 (scope, low, repo): accepted. Gate B tells the owner the first 80 shuffled clips suffice; no rerun.
- E3-12 (scope, low, repo): accepted. At most one resolution sentence; D1 default rows repo only; no expansion of the 30-segment arms.

Done rule: no open high gap and no open medium body gap after acting; the open items are text gaps for the draft. Round 2 is skipped.
