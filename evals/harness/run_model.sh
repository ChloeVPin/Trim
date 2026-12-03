#!/usr/bin/env bash
# Evaluate the released skill on one more model, the way run_final.sh did for
# Haiku and Opus: validate the probes on it, trim every file with the one-line
# request and with the skill, run the trimmed versions, score the trims.
# Cheapest work first; every step is resumable, so rerun to pick up where it stopped.
#
#   harness/run_model.sh sonnet-medium opus-medium    # config to test, model that judges its reports
#
# The judge must be another model (rubric.py refuses one that would grade its own trims).
# Leave it out to skip the judged scores; the deterministic ones are still written.
set -u
cd "$(dirname "$0")/.."
CONFIG=${1:?usage: run_model.sh CONFIG [JUDGE_CONFIG]}
JUDGE=${2:-}
SKILL=../skills/trim
LOG=results/logs
mkdir -p "$LOG"
rm -f results/.limit_hit  # a limit hit by an earlier invocation must not stop this one at step one

if [ ! -f results/probe_runs.jsonl ] && [ -f results/probe_runs.jsonl.gz ]; then
  echo "run: gunzip -k results/probe_runs.jsonl.gz   (new runs are appended to the plain file)"; exit 2
fi

step() { echo "=== $(date -u +%H:%M:%S) $*"; }
stop_if_limited() { if [ -f results/.limit_hit ]; then echo "usage limit reached at $(cat results/.limit_hit); stopping"; exit 3; fi; }

step "probes: none and original, which decide the valid checks"; python3 harness/probe.py --files all --arms none,original --configs "$CONFIG" --trials 3 --concurrency 6 --budget 1.5 --timeout 900 > "$LOG/${CONFIG}_probe_baselines.log" 2>&1; stop_if_limited
step "trims: one-line request";                                  python3 harness/trim.py --arm oneline --files all --configs "$CONFIG" --k 3 --concurrency 3 > "$LOG/${CONFIG}_trim_oneline.log" 2>&1; stop_if_limited
step "trims: skill";                                             python3 harness/trim.py --arm skill --skill-dir "$SKILL" --files all --configs "$CONFIG" --k 3 --concurrency 3 > "$LOG/${CONFIG}_trim_skill.log" 2>&1; stop_if_limited
step "probes: trimmed arms";                                     python3 harness/probe.py --files all --arms oneline,skill --configs "$CONFIG" --trials 3 --concurrency 4 --budget 1.5 --timeout 900 > "$LOG/${CONFIG}_probe_trimmed.log" 2>&1; stop_if_limited
step "target-model handling";                                    python3 harness/asktest.py --skill-dir "$SKILL" --configs "$CONFIG" --n 3 > "$LOG/${CONFIG}_asktest.log" 2>&1; stop_if_limited
step "token counts on this model's tokenizer";                   python3 harness/tokens.py --files all --arms original,oneline,skill --configs "$CONFIG" > "$LOG/${CONFIG}_tokens.log" 2>&1; stop_if_limited
if [ -n "$JUDGE" ]; then
step "reports judged by $JUDGE";                                 python3 harness/rubric.py --arms oneline,skill --files all --configs "$CONFIG" --judge --judge-config "$JUDGE" > "$LOG/${CONFIG}_rubric.log" 2>&1; stop_if_limited
fi
step "done. Tables: python3 harness/report.py full --configs $CONFIG --arms original,oneline,skill --labels Original,One-line,trim"
