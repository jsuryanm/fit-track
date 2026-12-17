.PHONY: test lint fixtures openapi data train eval export rescore-local web-test web-build deploy retrain

test:            ## Python tests
	uv run pytest

lint:            ## Lint + types
	uv run ruff check .
	uv run mypy src

fixtures:        ## Regenerate Python→TS parity fixtures (run after changing the Scorer)
	uv run python scripts/make_fixtures.py

openapi:         ## Export the API schema and regenerate web API types
	uv run --extra api python scripts/export_openapi.py
	cd web && npm run gen:api

data:            ## Download-free prep: expects raw datasets under data/raw (see data/LICENSES.md)
	uv run --extra train dvc repro prepare

train:           ## Pose fine-tune + segmenter + (v1.1) judge. Needs a GPU for the pose stage.
	uv run --extra train dvc repro train_pose train_segmenter

eval:            ## Metrics + eval gate on the frozen test sets
	uv run --extra train dvc repro evaluate
	uv run python -m ippt.eval.gate metrics/candidate.json

export:          ## Export ONNX models to models/
	uv run --extra train dvc repro export

rescore-local:   ## Score a local video: make rescore-local VIDEO=clip.mp4 STATION=push_up
	uv run --extra serve python -m ippt.video $(VIDEO) --station $(STATION)

web-test:
	cd web && npm test

web-build:
	cd web && npm run build

deploy:          ## Build and deploy the AWS stack (needs AWS credentials)
	cd infra && sam build && sam deploy

retrain:         ## Pull opt-in clips, teacher-label, retrain, gate
	bash scripts/retrain.sh
