FROM python:3.12

WORKDIR /app

COPY pyproject.toml pdm.lock README.md ./

COPY src ./src

RUN pip install --no-cache-dir pdm

RUN pdm install --prod

ENTRYPOINT ["pdm", "run", "python", "-m", "user_backend"]
