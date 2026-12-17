# FastAPI on Lambda (container image). Build from the repo root:
#   docker build -f services/api/Dockerfile -t ippt-api .
FROM public.ecr.aws/lambda/python:3.12

COPY pyproject.toml README.md LICENSE ./
COPY src ./src
RUN pip install --no-cache-dir ".[api]"
COPY services ./services

CMD ["services.api.main.handler"]
