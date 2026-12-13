# Gap ledger

| id | stage | kind | sev | where | claim | action | status |
|---|---|---|---|---|---|---|---|
| P1-1 | plan | text | medium | body | No bar for "well enough to label": no chance or human row | add chance (1/3) and the paper's human MCQ accuracy as reference lines; decision rule in plan | superseded (plan v2) |
| P1-2 | plan | text | medium | body | Promise and H4 section title assume E4's result | H4 decision rule written before E4; section title after the run | superseded (plan v2) |
| P1-3 | plan | code | medium | repo | E4 analysis missing: pair alone vs batched, tokens and latency per question | write analysis, own run tag | superseded (plan v2) |
| P1-4 | plan | scope | medium | repo | E4's d1 arm (528 billed calls) only reconfirms D1 independence | d2:high on all 150 clips; d1:high alone only on the 30 E5 clips | superseded (plan v2) |
| P1-5 | plan | experiment | medium | repo | E5 noise floor covers only d2 batched | add d1:high to E5; widen if D2 is not bitwise stable | superseded (plan v2) |
| P1-6 | plan | experiment | medium | repo | Gate compared at one raw threshold, no CI | risk-coverage curve with clip-bootstrap CI, coverage at matched accuracy 0.95; t=0.9 as the reader example | superseded (plan v2) |
| P1-7 | plan | text | medium | repo | Contamination risk (public DeepMind benchmark) unmentioned | one limits sentence in the post, note in repo | superseded (plan v2) |
| P1-8 | plan | experiment/scope | medium | repo | Prompted generative baseline (E6) missing vs out of scope | owner decides at Gate A; recommend park | superseded (plan v2) |
| P1-9 | plan | scope | low | repo | Judge paragraph off the video promise | one sentence with link | superseded (plan v2) |
| P2-1 | plan | experiment | high | body | E3 mixes model and resolution (d2:high vs d1:default) | H1 = d2:high vs d1:high on all 200; d2:low and d1:default on 30 segments only; design picked on D2, said so | accepted |
| P2-2 | plan | experiment | high | repo | No label-only control: text alone may reveal corruptions | E2b: chosen design, same variants, no video; AUROC by type; one sentence in post | accepted |
| P2-3 | plan | experiment | high | repo | Corrupted labels may still be true of the clip | exclusion rule (swap not in own or adjacent labels); audit 20 per type from frame strips; invalid rate in repo | accepted |
| P2-4 | plan | experiment | high | body | E6 has no comparison group, not blind | at the fixed threshold, 40 flagged + 40 unflagged real labels, shuffled, judged blind; real-error rate per group with Wilson CI | accepted |
| P2-5 | plan | experiment | medium | repo | Min over clauses depends on clause count | absent donor with the same clause count; AUROC by clause count; mean-score check | accepted |
| P2-6 | plan | code | medium | repo | Per-clause call count unclear | all clause questions go in one call per variant (calls unchanged); tokens recounted | accepted |
| P2-7 | plan | text | medium | repo | H2/H5 rules ignore noise; threshold fit on the same labels | clip-bootstrap CIs on type differences; 2-fold cross-fit threshold | accepted |
| P2-8 | plan | scope | low | repo | E5 D1 arm and judge results add nothing to the post | E5 on d2 only; judge results repo-only, zero post sentences | accepted |
