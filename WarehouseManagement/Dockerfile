# Dockerfile
# SlaughterERP - WareHouse Service
# Optimized, secure, multi-stage production-ready image

# ────────────────────── Stage 1: Builder ──────────────────────
FROM python:3.12-slim-bookworm AS builder

# Prevent .pyc files and enable unbuffered output
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Install build dependencies in a single layer
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        build-essential \
        libpq-dev \
        gcc \
        curl && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python dependencies in a clean, cache-friendly way
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# ────────────────────── Stage 2: Runtime ──────────────────────
FROM python:3.12-slim-bookworm

LABEL org.opencontainers.image.title="SlaughterERP - WareHouse Service" \
      org.opencontainers.image.version="1.0" \
      org.opencontainers.image.authors="Your Team"

# Security & performance settings
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DEBIAN_FRONTEND=noninteractive

# # Create non-root user
# RUN addgroup --system appgroup && \
#     adduser --system --ingroup appgroup appuser

# Install only runtime system dependencies
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        libpq5 \
        netcat-openbsd \
        curl && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy Python environment from builder
COPY --from=builder /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# Copy application code
COPY . .

# Ensure scripts are executable
RUN chmod +x ./entrypoint.sh

# # Create required directories and set proper ownership
# RUN mkdir -p /app/configs/static /app/configs/media && \
#     chown -R appuser:appgroup /app

# # Switch to non-root user
# USER appuser

# Expose port
EXPOSE 8000

# Healthcheck
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:8000${HEALTHCHECK_URL:-/health/} || exit 1

# Entrypoint
ENTRYPOINT ["./entrypoint.sh"]