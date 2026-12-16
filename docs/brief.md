# Brief

- **Topic:** Gemini Decision 2 as a first-pass reviewer of egocentric action labels, the kind of data Physical AI now trains on (NVIDIA Human-1M).
- **Environment:** Decisions API (`/v1beta/decisions`), google-genai 3.9.0 (Python >= 3.11), the owner's Gemini API key (paid-tier limits). Decision 2 is early access, free during the program; Decision 1 is billed (cents). Local WSL, ffmpeg for cutting clips; no accelerator.
- **Reader:** people who build or buy human video data for robot learning and video models (dataset teams, labeling vendors, researchers), who know action labels but haven't used the Decisions API.
- **Promise (owner approved 2026-12-13, "제안대로"):** Decision 2 is a useful first-pass ranker for egocentric labels: send the top tenth to a human and you catch about half the wrong ones, most of the missing-action and wrong-hand errors, but few wrong verbs. (Earlier draft: "well enough to send only the doubtful ones to a human"; H5 missed, 54% < 60%.)
- **Main question:** Can a model that returns probabilities check egocentric action labels, and which mistakes does it catch?
- **Build-up (context):**
  - NVIDIA Human-1M (Nov 2026): 1M hours of egocentric human work, 100K hours open under CC BY 4.0, used for Cosmos and GR00T; T2 labels are 1-10 s segments with hand, verb and object. https://huggingface.co/datasets/nvidia/PhysicalAI-Human-1M-100K
  - Its own card: four quality gates with human review; 25-week audit history of 561K accepted hours vs 461K gross rejected submission hours.
  - CoRL 2026 (Austin, Nov 9-12): NVIDIA Video-to-Data challenge (egocentric video to policy), Ego2Robot spotlight; human egocentric video is becoming robot training data. https://www.nvidia.com/en-us/events/corl/
  - Ego4WAM (arXiv 2609.40341) filters public egocentric data with temporal and geometric QC.
- **Prior work:** Decisions API launch post (https://blog.google/innovation-and-ai/technology/developers-tools/gemini-decisions-api/); my Decision 1 judge post (https://bzantium.github.io/posts/gemini-decision-judge/); mistake detection in egocentric procedural video (PREGO arXiv 2404.01933, EgoOops arXiv 2410.05343), which detect the performer's mistakes, not annotation errors.
- **What this post adds:** a measured look at a calibrated-probability model as an annotation reviewer on real egocentric robot-learning data: which error types it catches, how much review it saves, and Decision 2 vs Decision 1.
- **Probe results:**
  - Human-1M access: public bucket, LeRobot v3.0; 77 of 80 sampled batches carry T2 segments (subtasks.parquet: text, episode, start, end). Remote ffmpeg seek cuts a 4.8 s 720p segment in about 5 s. results/probe/h1m_seg_strip.jpg.
  - One segment, true label vs four corruptions (results/probe/h1m_probe.txt): the naive "is the label fully correct?" question says "no" to every variant (true 0.81, corrupted 0.87-0.98), so a fixed 0.5 cut is useless, but the order is right (true label lowest). The reason question picks the right error type for hand, verb (low res), object and absent. T2 labels hold several clauses per segment, so per-clause questions may work better.
  - Earlier: ultra_high refused for video; medium = low on video; no reasoning knob; Perception Test MCQ D2 0.854 vs D1 0.731 (docs/results.md, kept as a repo result).
- **Narrative style:** Investigation (spine), because the first naive reviewer fails in an instructive way (it doubts everything) and the post finds the question design and threshold that work; one comparison section (D2 vs D1, resolution).
- **Hypotheses** (pre-registered at Gate A; outcomes and the E3 review notes are in docs/results.md: H1's rule holds at 0.819 but the batch-cluster CI includes 0.80; H3 per type is read against each reason's default rate on true labels, and its object part fails):
  - H1: Decision 2 ranks true labels above corrupted ones (AUROC >= 0.80), and better than Decision 1 (paired CI excludes 0). False if AUROC < 0.80 or the CI includes 0.
  - H2: catch rate depends on the error type: absent and object errors are caught more often than hand and verb errors at the same threshold. False if hand or verb is caught at least as often as object.
  - H3: when it flags a corrupted label, its reason is right more often than chance (25%) and right on most absent and object errors. False if reason accuracy is <= 40%.
  - H4: per-clause questions ("does this clause happen in the clip?") separate true from corrupted labels better than one whole-label question. False if AUROC is not higher (paired CI).
  - H5: with a threshold that lets 90% of true labels pass, it catches most corrupted labels (>= 60%), so a human reviews a minority of clips. False if < 60%.
- **Structure:**

  | part | section | job | words |
  |---|---|---|---:|
  | puzzle | Physical AI runs on human video, and someone checks the labels | build-up: Human-1M, its audit numbers, CoRL; my motive | 450 |
  | setup | A label, a clip, a question | Decisions API in brief; how a T2 segment and label go in; how corruptions are made | 450 |
  | first try | The reviewer that doubted everything | naive question says no to all; ranking is still right | 400 |
  | the fix | Set the bar on true labels | threshold from true labels (90% pass), catch rate at it; main figure (catch rate by error type, E1); one sentence that per-clause questions did worse (0.77 vs 0.82) | 700 |
  | why | What it catches and why it misses | hand and verb vs object and absent; reason accuracy; examples | 500 |
  | comparison | Decision 1, and the resolution knob | D2 vs D1, low vs high, one line on Perception Test | 350 |
  | what I'd do | A reviewer in the loop | review saved at a threshold, share of real labels it flags (model side only, E6 verdicts parked), limits, how it was measured | 400 |

- **One post or a series:** one post.
- **Title candidates:**
  1. "A Second Pair of Eyes for Egocentric Labels: Gemini Decision 2 on NVIDIA Human-1M"
  2. "Can Gemini Decision 2 Review the Labels Physical AI Trains On?"
  3. "Checking Egocentric Action Labels with Gemini Decision 2"
- **Cover idea:** a hand-drawn checklist pinned beside a strip of first-person frames (hands on a workbench); most checkboxes get a quiet tick, a few get a red question mark that points to the frame where the label and the picture disagree. Message line: "Let it tick the easy ones; look at the question marks." No numbers; palette differs from the last two covers.
- **Limits to state:** corruptions are synthetic and may be easier than real annotator errors (the real-label audit E6 checks this a little); one dataset; every run used the early-access endpoint before launch.
- **Out of scope:** T1 episode summaries, 3D hand tracks, segment boundary precision (timing in tenths of a second), generative Gemini baselines, PDFs, pricing claims.
- **Data terms:** Human-1M CC BY 4.0 (attribute NVIDIA); clips stay in .cache and are not redistributed; a few frames in figures with attribution.
- **Companion repo:** working folder `~/project/gemini-decision-2-eap` (local, private); public name proposed `gemini-decision-2-label-review`.
- **Confidentiality terms:** "Confidential. Covered by your Trusted Tester Agreement and under embargo until further notice. Access is enabled ... for internal testing only (not production). Please don't share outputs, benchmarks, or details publicly before launch." (program email, 2026-12-11). Owner approved (2026-12-13, "제안대로 진행해줘") keeping the post branch local until launch.
- **Owner decisions 2026-12-13:** Human-1M as the main data (EPIC-KITCHENS as backup only); reasons: hand, action, object, absent; Perception Test results to the repo with one sentence in the post; run.js after Gate A.
- **Motive (owner, 2026-12-13):** "I work on video language models, so reviewing video labels by hand is part of the job, and human review is slow. If a model could do a fast first pass, and its verdicts tracked human reviewers' closely, I could put it to real use." Never name the employer.
- **Human reference:** Human-1M labels are human-made and human-audited (true class); corruptions are known-wrong. E6's blind human verdicts come from the owner only (option A, 80 clips via a blind judging page); the owner can't label yet, so E6 model calls and the judging page are prepared but the verdicts stay pending. Never substitute an agent's judgment for the owner's.
- **Run constraints (binding for every agent):**
  - Nothing leaves this machine: no git push, no GitHub repo creation, no blog PR, no posting, no sending feedback. The blog draft lives on a local branch of ~/project/bzantium.github.io and is never pushed; preview locally.
  - Blog PR exception (owner, 2026-12-13, under the Gate A approval): until launch the local post branch post/gemini-decision-2-label-review (da9e79c) plus docs/reviews/preview/ stand in for the blog PR; the run goes on to Gate B with blog-pr recorded as this exception. The real PR is pushed and opened at launch, and blog-pr is then ticked with its URL.
  - No "EAP", "trusted tester" or the early-access model id in any text meant for publication; call it Gemini Decision 2.
  - Commits: author bzantium <19511788+bzantium@users.noreply.github.com>, no Co-Authored-By or Claude-Session trailers, no Claude footer anywhere.
  - Secrets: GEMINI_API_KEY is read with eval "$(grep -E '^export GEMINI_API_KEY=' ~/.zshrc)"; never print, log or commit it.
  - No employer name; no middots or em dashes in user-facing text; owner-facing messages in Korean.
  - At most one headless Chrome, killed by PID; don't touch the process on port 8765.
- **Published:** PR #101 merged 2026-12-16, live 2026-12-17 09:00 KST; **Announced:** not yet
- **Going public:** 2026-12-16 (owner approved with the 12/17 date)

## Gate A

- **Approved:** 2026-12-13. Owner: "제안대로 해주고 계산상한은 없이진행. 근데 지금 당장은 내가 직접 레이블링할 수 없어서 일단 그외것 먼저 진행해줘." Title 1, repo name gemini-decision-2-label-review, human reference option A (owner verdicts later), run.js for the rest.
- **Compute cap:** none set by the owner (Decision 2 free; Decision 1 billed, expected about USD 1). Planned: about 3,800 Decision 2 and 1,150 Decision 1 calls; anything far beyond the plan is journaled with why.
- **Changes applied:** plan.md E6 row and decision rule (owner verdicts via a blind judging page, pending; the agent never judges), compute line (no cap). Title: candidate 1.
- **Companion repo on GitHub:** not created. The run constraints above (nothing leaves this machine, no GitHub repo creation) override the default Gate A step; the planned name is bzantium/gemini-decision-2-label-review, created private only when the owner lifts the constraint. The local working folder keeps its name.
- **Owner's open question (same message):** "아니면 일부러 틀린라벨은 빼고 실험 진행하면 직접 안해도 되지 않을지?" E1-E5 and E0 need no owner labels (corruptions are known-wrong, true labels are human-audited), so they run now. Only E6 (are the real labels the model flags actually wrong?) needs a human; dropping it would remove the real-error check, not the need for labels. To answer at the next owner message.
