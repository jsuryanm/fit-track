.PHONY: test lint fixtures openapi data train eval export rescore-local web-test web-build deploy retrain courses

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
	uv run --extra train dvc repro prepare_penn

train:           ## Pose fine-tune + segmenter + (v1.1) judge. Needs a GPU for the pose stage.
	uv run --extra train dvc repro train_pose train_segmenter

eval:            ## Metrics + eval gate on the frozen test sets
	uv run --extra train dvc repro evaluate
	uv run python -m ippt.eval.gate metrics/candidate.json

export:          ## Export ONNX models to models/
	uv run --extra train dvc repro export

rescore-local:   ## Score a local video: make rescore-local VIDEO=clip.mp4 STATION=push_up
	uv run --extra serve python -m ippt.cli score-video $(VIDEO) --station $(STATION)

web-test:
	cd web && npm test

web-build:
	cd web && npm run build

deploy:          ## Build and deploy the AWS stack (needs AWS credentials)
	cd infra && sam build && sam deploy

COURSE_NBS = $(shell find courses -name '*.ipynb' -not -path '*/.ipynb_checkpoints/*' 2>/dev/null | sort)

courses:         ## Check, execute (on copies) and deprecation-scan course notebooks; run FastAPI lessons
	uv run python .claude/skills/course-notebooks/scripts/check_notebook.py $(COURSE_NBS)
	for nb in $(COURSE_NBS); do CUDA_VISIBLE_DEVICES= uv run --all-extras --group courses jupyter nbconvert --to notebook --execute \
		--ExecutePreprocessor.timeout=900 --output-dir /tmp/courses-run/$$(dirname $$nb) $$nb || exit 1; done
	uv run python .claude/skills/course-notebooks/scripts/check_deprecations.py $(addprefix /tmp/courses-run/,$(COURSE_NBS))
	for f in courses/fastapi/*.py; do uv run --all-extras --group courses python \
		-W error::DeprecationWarning:__main__ -W error::FutureWarning:__main__ -W error::UserWarning:__main__ $$f > /dev/null || exit 1; done

retrain:         ## Pull opt-in clips, teacher-label, retrain, gate
	bash scripts/retrain.sh
