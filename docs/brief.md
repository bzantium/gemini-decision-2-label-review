# Brief

- **Topic:** Gemini Decision 2 as a video labeler: multiple-choice questions about short clips, answered with calibrated probabilities, compared with Decision 1.
- **Environment:** Decisions API (`/v1beta/decisions`), google-genai 3.9.0 (Python >= 3.11), the owner's Gemini API key (paid-tier limits). Decision 2 access is early access, free during the program. Local WSL only, no accelerator.
- **Reader:** developers who label or filter video with models (dataset building, eval sets, content triage), who know what an LLM API is but haven't used the Decisions API.
- **Promise:** Decision 2 answers questions about a video well enough to label it, and its confidence tells you which answers to keep; ask for high resolution and send all of a clip's questions in one call.
- **Main question:** Can a model that returns probabilities instead of text label video clips I would otherwise label by hand, and how far can I trust its confidence?
- **Prior work:**
  - Decisions API launch post, https://blog.google/innovation-and-ai/technology/developers-tools/gemini-decisions-api/ (Decision 1: text and image, calibrated probabilities, questions independent).
  - My Decision 1 judge post, https://bzantium.github.io/posts/gemini-decision-judge/ (text pairwise judge, calibration tie with Flash-Lite, order flips 13.2%).
  - Perception Test, https://github.com/google-deepmind/perception_test (Patraucean et al., NeurIPS 2023 D&B): MCQ video benchmark, CC-BY 4.0.
  - Decision 2 docs (program material, not public yet): resolution levels, 1,000 questions per call, video and PDF.
- **What this post adds:** the first measured look at Decision 2 on video: accuracy, confidence gating and the resolution knob on a public benchmark, and whether batching a clip's questions changes the answers.
- **Probe results:**
  - Access and call shape work for both models with Files API URIs; results/probe/video_smoke.jsonl (2 clips x 5 configs, all ok).
  - `ultra_high` is refused for video (400, LOW/MEDIUM/HIGH only); docs/blockers.md K1.
  - Tokens for a 30 s clip: low 66/frame, high 264/frame; medium = low (same tokens, identical answers on all 150 clips in the full run).
  - No reasoning or thinking parameter exists (request = input, model, questions).
  - Full runs already done (free): video-2026-12-13 (150 clips, 528 questions, 5 configs, 750/750 ok); judge E1/E5 on both models.
- **Narrative style:** Comparison (Decision 2 vs Decision 1, and resolution levels) with one tutorial section (how to send a clip and ask all its questions), because the reader wants to know whether to switch and how to call it.
- **Hypotheses:**
  - H1: Decision 2 answers more questions correctly than Decision 1 at the same resolution (false if the paired 95% CI includes 0).
  - H2: Decision 2's confidence is a usable gate: at confidence >= 0.9 it keeps more answers than Decision 1 at no lower accuracy (false if it keeps fewer or accuracy drops).
  - H3: high resolution is worth it on Decision 2 and medium adds nothing over low for video (false if high-low CI includes 0, or medium differs from low).
  - H4: asking all of a clip's questions in one call gives the same answers as asking each alone (false if accuracy or verdicts change beyond the noise of repeats; Decision 2's text judge already moved up to 0.054 with 99 extra questions).
- **Structure:**

  | part | section | job | words |
  |---|---|---|---:|
  | question | Why I wanted a labeler with probabilities | motive, what Decisions API is, what Decision 2 adds | 350 |
  | shared model | One call per clip | how a clip goes in (upload, resolution) and how its questions come back (tutorial snippet) | 400 |
  | difference 1 | Decision 2 sees more in the same frames | H1 accuracy, by question area; main figure | 600 |
  | difference 2 | Confidence you can gate on | H2 kept-vs-accuracy curve | 500 |
  | difference 3 | Resolution: high pays, medium is low | H3, cost in tokens and latency | 350 |
  | difference 4 | One call per clip, or one per question? | H4 on video (title after E4), the text-judge drift in one sentence | 350 |
  | when to use which | What I'd do with it | guidance, limits, how it was measured note | 300 |

- **One post or a series:** one post.
- **Title candidates:**
  1. "Labeling Video with Probabilities: Gemini Decision 2 on Perception Test"
  2. "Can Gemini Decision 2 Label My Video Clips?"
  3. "Gemini Decision 2 Watches Video: Accuracy, Confidence and the Resolution Knob"
- **Cover idea:** a strip of film frames flowing through a sieve or sorting gate: clips the model is sure about drop into a "kept" tray, the unsure ones stay on top for a human. Message line: "Keep what it's sure of, look at the rest." No numbers. Palette differs from the last two covers (kitchen-scale kraft photo, agentic RL).
- **Limits to state:** Perception Test is public and from DeepMind, so both models may have seen it; absolute accuracy may be optimistic, the D1/D2 gap less so.
- **Out of scope:** generative Gemini baselines (unless approved, see plan E6), PDFs and images, open-ended answers, production cost claims (pricing not public), models other than Decision 1 and 2.
- **Companion repo:** working folder `~/project/gemini-decision-2-eap` (local, private); public name proposed `gemini-decision-2-video` (no "EAP" in public names).
- **Confidentiality terms:** "Confidential. Covered by your Trusted Tester Agreement and under embargo until further notice. Access is enabled ... for internal testing only (not production). Please don't share outputs, benchmarks, or details publicly before launch." (program email, 2026-12-11). The blog repo is public, so the post branch stays local (not pushed) until launch.
- **Published:** not yet; **Announced:** not yet
- **Going public:** not yet

## Gate A

- **Approved:** pending
- **Compute cap:** pending
