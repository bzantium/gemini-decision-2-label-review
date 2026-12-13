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
