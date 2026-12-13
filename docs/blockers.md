# Blockers and risks

| id | type | summary | repro | tried | class | status |
|---|---|---|---|---|---|---|
| K1 | blocker | `resolution: "ultra_high"` on video returns 400 "media resolution ULTRA_HIGH is not supported for video content; supported levels are LOW, MEDIUM, HIGH", while the EAP email lists ultra_high for visual inputs | bench_video probe 2026-12-13 | low/medium/high work | platform | worked around (dropped ultra_high for video) |
| K2 | note | Decisions API has no reasoning/thinking knob (request = input, model, questions) | SDK createdecisionrequest.py | - | - | info |
| R1 | risk | D2 latency vs D1: first text probe D2 0.96 s vs D1 0.27 s; 30-call burst on D2 1.0-1.5 s | measured in D runs | - | - | open |
