# ── Build stage: install Python dependencies into a virtualenv ───────────────
FROM python:3.11-slim AS build

# Compilers are only needed if a dependency has no prebuilt wheel; they stay in
# this stage and never reach the final image.
RUN apt-get update && apt-get install -y --no-install-recommends gcc g++ \
    && rm -rf /var/lib/apt/lists/*

RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

WORKDIR /app
# Exact, pinned versions (see requirements.lock) for reproducible images.
COPY requirements.lock .
RUN pip install --no-cache-dir -r requirements.lock

COPY pyproject.toml setup.py MANIFEST.in README.md ./
COPY geodata_inspector/ ./geodata_inspector/
RUN pip install --no-cache-dir --no-deps .

# ── Runtime stage ────────────────────────────────────────────────────────────
FROM python:3.11-slim

# libexpat is required by the GDAL bundled in the rasterio / fiona wheels.
RUN apt-get update && apt-get install -y --no-install-recommends libexpat1 \
    && rm -rf /var/lib/apt/lists/*

RUN useradd --create-home --uid 1000 app \
    && mkdir -p /data/geodata_preview \
    && chown app:app /data/geodata_preview

COPY --from=build /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    GEODATA_PREVIEW_DIR=/data/geodata_preview \
    GEODATA_REFERENCE_DIR=/app/reference_file \
    HOST=0.0.0.0 \
    PORT=5050

WORKDIR /app
COPY --chown=app:app web_app/ ./web_app/
COPY --chown=app:app reference_file/ ./reference_file/

USER app

# Pre-install the DuckDB spatial extension (for the runtime user) so the
# container works without outbound internet access.
RUN python -c "import duckdb; c=duckdb.connect(); c.execute('INSTALL spatial; LOAD spatial;')"

EXPOSE 5050
# Shell form so HOST / PORT are honoured; exec keeps gunicorn as PID 1.
# One worker: batch/preview state is held in process memory.
CMD exec gunicorn \
     --bind "${HOST}:${PORT}" \
     --workers 1 \
     --timeout 300 \
     --worker-class sync \
     web_app.app:app
