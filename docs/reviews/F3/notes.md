# F3 fresh reader: what changed and what was left

Reader verdict: remembered point is the promise, cover carries it, reads straight through.
This ends the cover loop (F1, F2, F3). Only small things the reader flagged were fixed.
Post commit: c80b6ea on post/gemini-decision-2-label-review (worktree bzantium.github.io-d2).

## Changed

- Subtitle and description: "about half of the labels I broke on purpose" / "about half of
  deliberately broken labels" (F4: the link card read as half of real errors).
- Swap-word sentence rewritten as what I did and why: swap words appear nowhere in the segment's
  label or its neighbors', so a broken label rarely turns out true by accident.
- Second-question note: says every number in the post comes from the two-question calls.
- "How it was measured": the split described in plain words, and "Both bars came out near 0.85"
  (fold bars 0.843 and 0.858 from analysis/labels.py crossfit_flags on E1; pooled 0.849).
- "A tenth of the pile ... holds about half of the mistakes" reworded: it sends about a tenth of
  the pile to a person and still flags about half of the mistakes, "at least of the kinds I broke".
- Decision 1 parenthetical (36%) cut (owner preference: fewer comparisons; the number stays in
  results.md).
- Paragraph under catch_by_type: four restated percentages cut to the verb's 29%.
- Wrong-hand sentence: the left-right vs both-hands split (not in the figure) softened to "the
  text alone catches many of them, and the clip adds more" (figure: 41% text, 65% with clip).

## Left, and why

- Cover: no cue that teal/mint means a wrong label (only the alt text says so), the bars read
  close to a bar chart, and the grid background echoes the 12/09 cover. F6 passes; the reader
  calls the legibility point acceptable for a cover. Same note from F1 and F2. Left for the owner
  at Gate B with a recommendation: keep, or redraw bars as label cards (text lines) on a plain
  gradient.
- 0.8 s latency in the code note: the reader skimmed it but did not get lost; one clause.
- og:image shows http://0.0.0.0:4000 on the local preview (jekyll serve artifact; production url
  is set in _config.yml).
- README "numbers in the post" map lists numbers the post no longer shows (now also Decision 1's
  36% at the bar); fix in repo-review (Phase 4).
- No wording was kept only because it was approved earlier.
