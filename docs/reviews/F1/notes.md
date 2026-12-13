# F1 fresh reader: what changed and what was left

Reader verdict: remembered point is the promise, cover carries it, did not read straight through
(lost at six places, skimmed from the wrong-hand bullet through the side checks).
Post commit: 58cb8cd on post/gemini-decision-2-label-review (worktree bzantium.github.io-d2).

## Changed (cut before adding)

- TL;DR bullet 1: "At the default 0.5 cutoff it flags 41% of correct labels, yet it still ranks
  wrong labels above correct ones"; AUROC left to the body. D1 bullet drops its AUROC too.
- Opening: "The first question I wrote made Decision 2 doubt almost everything" (overstated, and
  the question never changed) is now "Taken at face value, Decision 2's answers sent four in ten
  correct labels back for review". Heading "The reviewer that doubted everything" is now
  "A reviewer that doubts too much"; "natural cut" is "default cutoff".
- Motive (F2): "its verdicts tracked a human reviewer's closely" softened to "tell me which clips
  to look at first", which is what the post measures; "I know that job" / "part of my job"
  merged into one sentence (F1 hook).
- After the code: the second question is named before the note that probabilities can move
  when another question shares the call.
- "How it was measured": cut to two sentences (repeat-call determinism, split halves, the
  still-true corruptions caveat); vendor split, batch resampling and label normalization stay in
  the repo.
- Per-clause attempt (F3): its own sentence as the first fix tried, before the cutoff fix.
- Wrong-hand bullet: fewer numbers. Wrong-verb bullet: the overlap clause (26) cut.
- Side checks: the mistake-type paragraph and the length paragraph are now one short paragraph
  with no numbers; Perception Test and the resolution paragraph moved out (already in the repo,
  README section A); D1 vs D2 keeps AUROC and catch rate only (13.5% / 10.5% cut).
- 500-label run (F4): one clause that 13% is a little more than the one in ten the bar was set for.
- Figure source lines: plain "Source: 200 Human-1M segments, five labels each (companion repo)"
  in analysis/plots.py; both figures regenerated and copied to the post.

## Left, and why

- og:image at http://0.0.0.0:4000: an artifact of `jekyll serve --host 0.0.0.0`, which overrides
  site.url; _config.yml has url https://bzantium.github.io, so the production build writes the
  real URL. No change.
- Cover background (F6 borderline): the blueprint grid echoes the 12/09 cutting-mat grid in idea,
  but colour, texture and palette differ, and the reader says the cover carries the point. Left
  for the owner at Gate B with a recommendation: keep, or swap the grid for a plain blue gradient
  if stricter variety is wanted. The next reader re-checks thumbnail legibility.
- "Video alone doesn't teach much." stays: it opens a paragraph and is followed by its reason in
  the same paragraph; the reader did not flag it as a standalone hook.
- README "numbers in the post" map still lists Perception Test and reason-question numbers that
  the post no longer shows; fix in repo-review (Phase 4), not here.
- No wording was kept only because it was approved earlier.
