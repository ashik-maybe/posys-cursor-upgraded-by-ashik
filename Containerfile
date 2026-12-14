FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# cairosvg loads libcairo via cairocffi, which is not in the slim base image.
RUN apt-get update \
    && apt-get install -y --no-install-recommends libcairo2 \
    && rm -rf /var/lib/apt/lists/*

RUN uv pip install --system --no-cache "Pillow>=11,<14" "cairosvg>=2.7,<3"

WORKDIR /app

COPY tools/ ./tools/
COPY sources/ ./sources/

RUN mkdir -p dist

ENTRYPOINT ["python3", "tools/build.py"]
