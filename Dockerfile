FROM python:3.12-slim

WORKDIR /app
COPY pyproject.toml README.md uv.lock ./
COPY src ./src
RUN pip install --no-cache-dir uv && uv sync --locked --no-dev
RUN useradd --system --home-dir /data solarline \
  && mkdir -p /data && chown solarline:solarline /data

VOLUME ["/data"]
USER solarline
HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
  CMD ["/app/.venv/bin/solarline", "--db", "/data/solarline.db", "health"]

ENTRYPOINT ["/app/.venv/bin/solarline"]
CMD ["--db", "/data/solarline.db", "health"]
