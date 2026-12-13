#!/usr/bin/env bash
# Candidate D: rerun the Decision 1 judge experiments (E1: 1,000 HelpSteer3 pairs, both orders;
# E5: multi-question independence) on one decision model. Usage: MODEL=<id> TAG=<tag> RPM=<n> bash scripts/run_d.sh
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
if [ -z "${GEMINI_API_KEY:-}" ]; then eval "$(grep -E '^export GEMINI_API_KEY=' ~/.zshrc)"; export GEMINI_API_KEY; fi
export DECISION_MODEL="$MODEL" D_RPM="${RPM:-300}" D_TPM="${TPM:-1000000}" RUN_TAG="$TAG"
mkdir -p "results/raw/$TAG/logs"
for e in E1 E5; do .cache/venv/bin/python bench/run.py --tag "$TAG" --exp "$e"; done
