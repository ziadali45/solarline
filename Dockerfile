FROM python:3.12-slim

WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir .
RUN useradd --system --home-dir /data solarline \
  && mkdir -p /data && chown solarline:solarline /data

VOLUME ["/data"]
USER solarline
HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
  CMD ["solarline", "--db", "/data/solarline.db", "health"]

ENTRYPOINT ["solarline"]
CMD ["--db", "/data/solarline.db", "health"]
