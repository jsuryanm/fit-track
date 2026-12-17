#!/usr/bin/env bash
# Retrain loop: pull opt-in clips -> teacher pseudo-labels -> retrain -> gate. Needs AWS creds + a GPU.
set -euo pipefail
: "${CLIPS_BUCKET:?set CLIPS_BUCKET}"
mkdir -p data/raw/opt_in_clips
aws s3 sync "s3://${CLIPS_BUCKET}/clips/" data/raw/opt_in_clips/ --exclude "*" --include "*.webm" --include "*.mp4"
uv run --extra train dvc repro train_pose train_segmenter evaluate
uv run python -m ippt.eval.gate metrics/candidate.json
