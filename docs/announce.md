# LinkedIn and X announcement (drafts, not posted)

Post: https://bzantium.github.io/posts/gemini-decision-2-label-review/ (local branch only, not live)
Repo: https://github.com/bzantium/gemini-decision-2-label-review (planned, not created)

Written 2026-12-13 (Phase 4, step blog-pr) to the post after F3 and R6. Nothing may be posted
before launch (embargo, docs/brief.md run constraints). Before posting: if Decision 2 has
launched by then, the post's "not yet released" and "pre-release" lines change, and these drafts
stay as they are (they don't say pre-release). Both links 404 until the post is merged and the repo
is public.

Checks: first two lines carry the hook; one number ("four in ten"); no middot, no em dash, no
"EAP", "trusted tester" or model id. X: 277 characters with the link counted as 23.

## LinkedIn

```
I asked a model to doubt human labels on robot-learning video. Taken at face value, it sent four in ten correct labels back for review.

Robots are starting to learn from first-person video of people at work, and every few seconds of that video carries a label a person wrote, like "pick up cup with right hand". Someone has to check those words against the clips, and it is slow.

So I tried Gemini Decision 2, a model that returns probabilities instead of text, as a first pass on NVIDIA's Human-1M data, with labels I broke on purpose so I knew which ones were wrong.

Its yes or no answers were no use as a filter. But its doubt came in the right order: wrong labels scored above right ones. The line between "pass" and "send to a person" had to come from the labels I already trusted, not from the model.

With that line it decides which clips a person looks at first. It is good at some kinds of mistakes and nearly blind to one, and a single example shows why.

How I set the bar, what it catches and what it can't see, with the code to rerun it:
📝 https://bzantium.github.io/posts/gemini-decision-2-label-review/
💻 https://github.com/bzantium/gemini-decision-2-label-review

#Gemini #PhysicalAI #DataLabeling
```

## X

```
I asked Gemini Decision 2 to doubt human labels on robot-learning video. At face value it sent four in ten correct labels back.

But its doubt came in the right order. Set the bar on labels you trust and it's a first-pass reviewer, with one blind spot.

https://bzantium.github.io/posts/gemini-decision-2-label-review/
```
