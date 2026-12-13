# F2 fresh reader: what changed and what was left

Reader verdict: remembered point is the promise, cover carries it, did not read straight through
(lost at seven places, skimmed from "What it catches and why it misses" through the Decision 1 section).
Post commit: 4d45428 on post/gemini-decision-2-label-review (worktree bzantium.github.io-d2).

## Changed (cut before adding)

- TL;DR: four bullets to three. Bullet 2 now says what the bar is (the score above which a label
  goes to a person), that it comes from about 100 trusted labels, and the result in words (about a
  tenth of the pile, about half of the wrong labels); the per-kind percentages are left to the
  figure. Decision 1 bullet cut. Verb bullet keeps 29% only.
- Probe paragraph (0.81 next to the shirt clip's 0.069) cut; the section opens on the 200 segments.
- Score name: the table header is now `doubt, P("no")`, the sentence before the table says the
  number is the probability of "no" to "is the label fully correct", and the code result ties
  0.069 to the table's 0.07. "P(\"not fully correct\")" is gone from the text ("doubt").
- Split: "Each bar below was set on the real labels of 100 segments and scored on the other 100,
  then the other way round" (matches analysis/labels.py crossfit_flags, 2 folds); "each half's bar"
  is now "the bar came from 100 real labels".
- Catches section: the four count bullets and the hand sub-split (73/121, 38/79) replaced by one
  prose paragraph, one clause per kind, no counts; the counts stay in the figure and results.md.
- The 12-of-20 frame check sentence cut (who judged was unclear; results.md E0 says it was the
  agent, and the post note already points to the corruption check in the repo).
- Second-question habit and long-label remark cut; one parenthetical after the code says the
  second question's answers are in the repo.
- "Decision 2 against Decision 1" section cut; one parenthetical sentence after the 54% keeps
  Decision 1's 36% at the same kind of bar (owner preference: fewer comparisons).
- Subtitle and description: "but it catches few wrong verbs".

## Left, and why

- og:image at http://0.0.0.0:4000: artifact of `jekyll serve --host 0.0.0.0`; _config.yml url is
  https://bzantium.github.io, so the production build writes the real URL (same as F1).
- Cover: reader says label cards read as a plain bar chart without the alt text, and repeats F1's
  note that the grid motif echoes the 12/09 cover. Both F6 and the cover check pass; left for the
  owner at Gate B with the F1 recommendation (keep, or a plain blue gradient for stricter variety).
- Opener "Robots are starting to learn from people." stays: reader says it runs into the paragraph
  rather than standing as a hook.
- README "numbers in the post" map now lists more numbers the post no longer shows (D1 AUROC 0.74,
  hand sub-split, E0 12 of 20, reason question); fix in repo-review (Phase 4).
- No wording was kept only because it was approved earlier.
