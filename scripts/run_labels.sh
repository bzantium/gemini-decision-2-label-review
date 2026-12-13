#!/usr/bin/env bash
# Label review on Human-1M T2 (docs/plan.md E1-E6). One run tag; each experiment in its own process.
# A tag whose stage already has records is refused; RESUME=1 fills its gaps instead (the committed
# tags are complete, so resuming them makes no calls). Clips must exist: python bench/h1m.py clips
# BASE_TAG (default label-2026-12-13) is the main run the check stage is analysed with.
#   RUN_TAG=label-$(date +%F) STAGE=design bash scripts/run_labels.sh   # E1, E2
#   RUN_TAG=label-$(date +%F) STAGE=rest DESIGN=whole bash scripts/run_labels.sh   # E2b, E3, E5, E6 (H4: whole-label won, docs/results.md lr_paired)
#   RUN_TAG=label-check-$(date +%F) BASE_TAG=label-$(date +%F) STAGE=check bash scripts/run_labels.sh   # E1h, E5b (review E3 checks)
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
if [ -z "${GEMINI_API_KEY:-}" ]; then eval "$(grep -E '^export GEMINI_API_KEY=' ~/.zshrc)"; export GEMINI_API_KEY; fi
TAG="${RUN_TAG:?set RUN_TAG}"; BASE="${BASE_TAG:-label-2026-12-13}"
P=.cache/venv/bin/python; R="$P bench/label_review.py --tag $TAG --resume"
case "${STAGE:-design}" in design) EXPS="E1 E2";; rest) EXPS="E2b E3 E5 E6";; check) EXPS="E1h E5b";; esac
if [ "${RESUME:-0}" != 1 ]; then
  for e in $EXPS; do
    if [ -s "results/raw/$TAG/$e.jsonl" ]; then
      echo "results/raw/$TAG/$e.jsonl already has records: pick a new RUN_TAG, or RESUME=1 to fill its gaps" >&2; exit 1
    fi
  done
fi
mkdir -p "results/raw/$TAG/logs"; L="results/raw/$TAG/logs"
case "${STAGE:-design}" in
  design)
    $R --exp E1 --design whole --configs d2:high > "$L/E1.log" 2>&1 &
    $R --exp E2 --design clause --configs d2:high > "$L/E2.log" 2>&1 &
    wait ;;
  rest)
    D="${DESIGN:?set DESIGN}"
    $R --exp E2b --design "$D" --configs d2:high --no-video > "$L/E2b.log" 2>&1 &
    $R --exp E3 --design "$D" --configs d1:high > "$L/E3.log" 2>&1 &
    $R --exp E3 --design "$D" --configs d2:low,d1:default --n 30 > "$L/E3s.log" 2>&1 &
    $R --exp E5 --design "$D" --configs d2:high --n 30 --rep 1 > "$L/E5.log" 2>&1 &
    $R --exp E6 --design "$D" --configs d2:high --split audit --variants true > "$L/E6.log" 2>&1 &
    wait ;;
  check)  # E1h: E1 again at a clean commit (provenance); E5b: same request with a freshly uploaded clip
    $R --exp E1h --design whole --configs d2:high --n 30 > "$L/E1h.log" 2>&1 &
    $R --exp E5b --design whole --configs d2:high --n 30 --fresh-upload > "$L/E5b.log" 2>&1 &
    wait
    $P analysis/labels.py "results/raw/$BASE" "results/raw/$TAG"
    exit ;;
esac
$P analysis/labels.py "results/raw/$TAG"
