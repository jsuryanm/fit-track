#!/usr/bin/env bash
# Retrain loop: retrain -> gate. Needs a GPU and the datasets under data/raw (see data/LICENSES.md).
# Opt-in clips are NOT pulled yet: clips are uploaded under `consent_rescore`, but training needs
# `consent_training`, and no stage labels them. Add the pull back together with a consent_training
# filter and a teacher-label stage (src/ippt/labeling/teacher.py), never as a plain bucket sync.
set -euo pipefail
uv run --extra train dvc repro train_pose train_segmenter train_segmenter_sit_up evaluate
uv run python -m ippt.eval.gate metrics/candidate.json
