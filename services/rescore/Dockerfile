# Clip re-scoring Lambda (container image: onnxruntime + OpenCV exceed the zip size limit).
#   docker build -f services/rescore/Dockerfile -t ippt-rescore .
# Model files are copied from ./models: fill it first with `uv run dvc pull` (or `make export`).
# pose.onnx is required; tcn_<station>.onnx, judge.onnx and versions.json are optional (the Lambda
# logs a warning and falls back to the threshold phase model / no learned judge).
FROM public.ecr.aws/lambda/python:3.12

COPY pyproject.toml README.md LICENSE ./
COPY src ./src
RUN pip install --no-cache-dir ".[api,serve]"
COPY services ./services
COPY models ./models
ENV IPPT_MODELS_DIR=/var/task/models

CMD ["services.rescore.handler.handler"]
