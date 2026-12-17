# Clip re-scoring Lambda (container image: onnxruntime + OpenCV exceed the zip size limit).
#   docker build -f services/rescore/Dockerfile -t ippt-rescore .
# Model files (pose.onnx, tcn_*.onnx, judge.onnx, versions.json) are copied from ./models, which the
# deploy workflow fills from the MLflow production registry before the build.
FROM public.ecr.aws/lambda/python:3.12

COPY pyproject.toml README.md LICENSE ./
COPY src ./src
RUN pip install --no-cache-dir ".[api,serve]"
COPY services ./services
COPY models ./models
ENV IPPT_MODELS_DIR=/var/task/models

CMD ["services.rescore.handler.handler"]
