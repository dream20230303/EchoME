# syntax=docker/dockerfile:1
# ── Stage 1: Build frontend ──
FROM node:20-alpine AS frontend-builder

WORKDIR /app/frontend_new
COPY frontend_new/package.json frontend_new/package-lock.json* ./
RUN --mount=type=cache,target=/root/.npm \
    npm install
COPY frontend_new/ .
RUN npm run build

# ── Stage 2: Build backend deps ──
FROM python:3.14-slim AS backend-builder

RUN pip install --no-cache-dir uv

WORKDIR /app/backend
COPY backend/pyproject.toml backend/.python-version* ./
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --no-dev --no-install-project

COPY backend/ .
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --no-dev && \
    find /app/backend/.venv -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null; \
    find /app/backend/.venv -name '*.pyc' -delete 2>/dev/null; true

# ── Stage 3: Runtime ──
FROM python:3.14-slim

# Install nginx and ffmpeg
RUN apt-get update && \
    apt-get install -y --no-install-recommends nginx ffmpeg && \
    rm -rf /var/lib/apt/lists/*

# Remove default nginx site to avoid conflicts with our config
RUN rm -f /etc/nginx/sites-enabled/default

# Copy backend venv and app
COPY --from=backend-builder /app/backend/.venv /app/backend/.venv
COPY --from=backend-builder /app/backend/app /app/backend/app
COPY --from=backend-builder /app/backend/pyproject.toml /app/backend/

# Copy frontend build output
COPY --from=frontend-builder /app/frontend_new/dist /usr/share/nginx/html

# Copy nginx config
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Copy entrypoint
COPY docker-entrypoint.sh /app/
RUN chmod +x /app/docker-entrypoint.sh

WORKDIR /app/backend

# Ensure storage directory exists and is writable
RUN mkdir -p /app/backend/storage/voices /app/backend/storage/audio

ENV PATH="/app/backend/.venv/bin:$PATH"
ENV STORAGE_DIR="/app/backend/storage"

EXPOSE 80

ENTRYPOINT ["/app/docker-entrypoint.sh"]
