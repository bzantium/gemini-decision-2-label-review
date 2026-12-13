# Brief

- **Idea:** Use Gemini Decision 2 (EAP) on two realistic workloads and send the team grounded feedback: (A) multiple-choice video QA on Perception Test, D2 at low/medium/high vs D1; (D) the Decision 1 pairwise-judge benchmark rerun on D2.
- **Platform and access:** Decisions API `/v1beta/decisions`, model `gemini-decision-2-eap` (vs `gemini-decision-1`), google-genai 3.9.0 (needs Python >= 3.11), key from the owner's zsh profile (allowlisted project). Burst of 30 parallel calls passed, so the key behaves like the paid EAP tier (600 RPM / 2M TPM).
- **Audience:** the Gemini API DevRel team (EAP feedback form), and the owner.
- **Pitch:** Where Decision 2 is better, worse or different from Decision 1 on video and on a text judge task, with numbers.
- **Why this platform:** new in D2: resolution levels for visual inputs, stronger video/PDF claims, recalibrated confidence, 1,000 questions per call, 262K context.
- **Scenario:** (A) one call per video asks all its questions; compare accuracy, calibration, latency and tokens across configs. (D) 1,000 HelpSteer3 pairs in both orders; accuracy, Brier, order flips, latency; E5 multi-question independence.
- **Success criteria:** S1 every planned call has a record; S2 tables for both A and D; S3 a feedback draft the owner can paste.
- **Deliverables:** results tables (docs/results.md), feedback draft (docs/feedback.md). Sending is the owner's call.
- **Confidentiality terms:** "Confidential. Covered by your Trusted Tester Agreement and under embargo until further notice. Access is enabled ... for internal testing only (not production). Please don't share outputs, benchmarks, or details publicly before launch." (EAP email, 2026-12-11). Repo stays local/private; nothing public.
- **Budget:** free during EAP (no spend). Feedback due Mon 2026-12-14.
- **Data:** HelpSteer3 validation (CC-BY-4.0), Perception Test validation mc_question (CC-BY-4.0), 150 videos / 528 questions, seed 20261213.
- **Non-goals:** generative Gemini baselines (paid), production claims.
- **Repo:** gemini-decision-2-eap (local, private)
- **Going public:** not yet (embargo)
