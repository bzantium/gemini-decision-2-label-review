# Notes

## Parked threads

- Judge (text) results and Perception Test MCQ: repo only (docs/results.md); Perception Test gets one sentence in the post, the judge none.
- PDF inputs, image resolution levels (ultra_high on images).

### Are the real labels the model flags actually wrong? (E6 verdicts, thread T2)

- **Seen so far:** at the E1 threshold the model flags 67 of 500 real Human-1M labels (13.4% [10.7, 16.7], results.md lr_audit); the blind manifest (67 flagged + 67 unflagged, shuffled) is in results/human_judge/ for tools/judge_ui.
- **Next experiment:** the owner judges the manifest; the first 80 clips of the shuffled order are enough (a prefix is a random subsample), the rest are optional (review E3-11).
- **Un-park when:** the owner has judged the manifest. Until then the post states only the model-side flag rate and one limit line (review E3-7).
- **Why parked:** needs the owner's verdicts, which the owner can't give yet (Gate A); the agent never judges in the owner's place.
- **Own post?** No; a follow-up section or update of this post.
