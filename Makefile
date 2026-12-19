.PHONY: versions db-up db-down test lint fixtures openapi data train eval export rescore-local web-test web-build deploy retrain notebooks

db-up:           ## Start the local Postgres the tests need
	docker compose up -d --wait postgres

db-down:         ## Stop it
	docker compose down

test:            ## Python tests (needs `make db-up`; CUDA hidden: the tests are CPU-only)
	CUDA_VISIBLE_DEVICES= uv run pytest

lint:            ## Lint + types
	uv run ruff check .
	uv run mypy src

fixtures:        ## Regenerate Python→TS parity fixtures (run after changing the Scorer)
	uv run python scripts/make_fixtures.py

openapi:         ## Export the API schema and regenerate web API types
	uv run --extra api python scripts/export_openapi.py
	cd web && npm run gen:api

data:            ## Download-free prep: expects raw datasets under data/raw (see data/LICENSES.md)
	uv run --extra train dvc repro prepare_penn

train:           ## Pose fine-tune + segmenter + (v1.1) judge. Needs a GPU for the pose stage.
	uv run --extra train dvc repro train_pose train_segmenter train_segmenter_sit_up

eval:            ## Metrics + eval gate on the frozen test sets
	uv run --extra train dvc repro evaluate
	uv run python -m ippt.eval.gate metrics/candidate.json

export:          ## Export ONNX models to models/
	uv run --extra train dvc repro export

versions:        ## Write models/versions.json (content hashes the re-score Lambda stores with each Attempt)
	uv run --extra train dvc repro versions

rescore-local:   ## Score a local video: make rescore-local VIDEO=clip.mp4 STATION=push_up
	uv run --extra serve python -m ippt.cli score-video $(VIDEO) --station $(STATION)

web-test:
	cd web && npm test

web-build:
	cd web && npm run build

deploy:          ## Build and deploy the AWS stack (needs AWS credentials)
	cd infra && sam build && sam deploy

NOTEBOOKS = $(shell find notebooks -name '*.ipynb' -not -path '*/.ipynb_checkpoints/*' 2>/dev/null | sort)

notebooks:       ## Check, execute (on copies) and deprecation-scan course notebooks; run FastAPI lessons
	uv run python .claude/skills/course-notebooks/scripts/check_notebook.py $(NOTEBOOKS)
	for nb in $(NOTEBOOKS); do CUDA_VISIBLE_DEVICES= uv run --all-extras --group notebooks jupyter nbconvert --to notebook --execute \
		--ExecutePreprocessor.timeout=900 --output-dir /tmp/notebooks-run/$$(dirname $$nb) $$nb || exit 1; done
	uv run python .claude/skills/course-notebooks/scripts/check_deprecations.py $(addprefix /tmp/notebooks-run/,$(NOTEBOOKS))
	for f in notebooks/fastapi/*.py; do uv run --all-extras --group notebooks python \
		-W error::DeprecationWarning:__main__ -W error::FutureWarning:__main__ -W error::UserWarning:__main__ $$f > /dev/null || exit 1; done

retrain:         ## Retrain the pose and segmenter models, then run the eval gate
	bash scripts/retrain.sh
