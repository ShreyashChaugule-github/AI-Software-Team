# syntax=docker/dockerfile:1

# --- Stage 1: build dependencies in an isolated layer ---
FROM python:3.11-slim AS builder

WORKDIR /build
COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

# --- Stage 2: minimal runtime image ---
FROM python:3.11-slim

# Security: run as a non-root user, never as root.
RUN useradd --create-home --shell /bin/bash appuser
WORKDIR /app

# Copy only installed packages from the builder stage (smaller final image).
COPY --from=builder /root/.local /home/appuser/.local
COPY . .

RUN chown -R appuser:appuser /app
USER appuser
ENV PATH=/home/appuser/.local/bin:$PATH
ENV PYTHONUNBUFFERED=1

# GOOGLE_API_KEY must be supplied at runtime via `docker run -e` or
# docker-compose env_file -- it is never baked into the image.
EXPOSE 8000

CMD ["uvicorn", "api.server:app", "--host", "0.0.0.0", "--port", "8000"]
