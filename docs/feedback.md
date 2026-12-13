# Gemini Decision 2 EAP feedback (draft, not sent)

Two workloads, run on 2026-12-13 with `gemini-decision-2-eap` and `gemini-decision-1`, google-genai 3.9.0.

## Quality vs gemini-decision-1

**Video (multiple-choice QA).** I used 150 Perception Test validation videos (about 30 s each, 528 questions). Each video was uploaded once through the Files API, and one call asked all of that video's questions.
- At `high`, accuracy went from 0.731 to 0.854: +12.3 points, 95% CI +8.3 to +16.5.
- At low resolution (D2 `low` vs D1 default), it went from 0.712 to 0.816.
- The biggest gains were on the physics and abstraction questions. Semantics was already high on D1.
- `high` beats `low` on D2 by 3.8 points (CI +0.5 to +6.9) for about 2.7x the input tokens.

**Text (pairwise judge).** I used 1,000 HelpSteer3 preference pairs, each asked in both orders.
- Accuracy is 0.801 vs 0.786 and Brier is 0.147 vs 0.152. Both differences are within noise.
- Order sensitivity improved clearly. The verdict flips when the two responses swap places on 7.7% of pairs, down from 13.2%. The mean gap between the two orders fell from 0.073 to 0.048.

**Video label review (egocentric).** I used 200 NVIDIA Human-1M segments (1-10 s, CC BY 4.0), each with its real action label and four corrupted versions (wrong hand, verb, object, or a label from elsewhere in the episode), one call per clip and label, both at `high`.
- Telling true from corrupted labels: AUROC 0.819 vs 0.735 for D1. At a threshold that flags 10.5% of true labels, D2 catches 54% of wrong labels, D1 36%.
- It clearly uses the video for missing actions (69% caught; 9% with the label text alone) and wrong hands (65%). Wrong verbs are weak (29%), and about as many are flagged from the text alone, so fine-grained action discrimination in short clips looks like the gap.
- Whole-label yes/no questions are biased toward "no": at 0.5, 41% of true labels are rejected. The ranking is right, so a threshold set on known-good labels works, but a docs note on choosing thresholds per question would help.
- Splitting a label into one question per clause in the same call did worse (AUROC 0.769) than one whole-label question.
- `low` vs `high` on 30 segments: AUROC 0.799 vs 0.807 at about 40% of the tokens, too few segments to call it a tie (paired CI -0.065 to +0.035). On Perception Test above, `high` beats `low` by 3.8 points.

## Calibration and thresholds

Calibration on video is good, and it got better at the higher resolution: ECE is 0.023 at `high` (D1: 0.038).

Confidence is now useful for gating. At confidence >= 0.9, D2 `high` keeps 64% of answers at 0.956 accuracy. D1 `high` keeps only 37% (at 0.934).

## Issues found

1. **`ultra_high` is rejected for video.** The call returns 400 "media resolution ULTRA_HIGH is not supported for video content; supported levels are LOW, MEDIUM, HIGH". The EAP email lists ultra_high for visual inputs, so the docs should say which content types accept it.
2. **`medium` behaves exactly like `low` for video.** On all 150 videos, input tokens are the same (about 66 tokens per frame) and the probabilities are bitwise identical. Either medium isn't applied to video, or it is an alias for low. In both cases it should be documented. `high` is about 264 tokens per frame.
3. **Answers now depend on the other questions in the call.** D1 gave bitwise identical answers for the judged question whether it was asked alone, beside 99 unrelated or related questions, or beside 999 fillers. D2 shifts the probability by up to 0.054.
   - With 99 unrelated questions, 18 of 100 pairs moved by more than 0.02, and 1 verdict flipped.
   - Repeating the same request is still bitwise stable, so this is interaction with the other questions, not sampling noise.
   - D1 rerun the same day is still fully independent (0.0 difference in every condition). D1 also reproduced its 2026-12-03 accuracy and flip rate exactly.
   - This matters to anyone who batches many questions and gates on fixed thresholds. It is also a behavior change from D1 that users may be relying on.
4. **Latency.**
   - Short text calls (about 1.2K tokens): p50 291 ms and p90 341 ms. D1 measured the same day gave p50 302 ms and p90 416 ms, so the tail is tighter but the median is about the same.
   - Video calls (one 30 s clip by URI, several questions): p50 about 2.5 s for both models. `high` adds little latency over `low` despite the 2.7x tokens.
   - The very first call of a session was slower (about 1 s).
5. **Onboarding.** google-genai 3.x needs Python >= 3.11. On 3.10, `pip install -U google-genai` silently stops at 2.33, which has no `decisions`. A one-line note in the quickstart would help.

## Multi-question calls

A one-call-per-video design (all questions together) worked well and kept latency flat. Point 3 above is the one caveat.
