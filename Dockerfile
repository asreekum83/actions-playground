# Container image for the version-tool web API.
#
# Build:  docker build --build-arg APP_VERSION=1.4.3 --build-arg GIT_SHA=abc1234 -t version-tool:1.4.3 .
# Run:    docker run --rm -p 8080:8080 version-tool:1.4.3
# Check:  curl http://localhost:8080/health

# Small official Python base image (Debian "slim" = fewer packages, smaller attack surface)
FROM python:3.12-slim

# No .pyc files in the image; print logs straight away (important for `docker logs` / `kubectl logs`)
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /srv

# Install dependencies BEFORE copying the code, so Docker can reuse this layer
# (cache) when only the code changes. Runtime packages only: no pytest in the image.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ app/

# Build info, passed in by the pipeline with --build-arg and kept as env vars,
# so GET /version shows exactly which build is running.
ARG APP_VERSION=dev
ARG GIT_SHA=unknown
ENV APP_VERSION=${APP_VERSION} \
    GIT_SHA=${GIT_SHA}

# Don't run as root inside the container
RUN useradd --uid 10001 --no-create-home appuser
USER appuser

EXPOSE 8080

# gunicorn = production web server (Flask's built-in server is for development only)
CMD ["gunicorn", "--bind", "0.0.0.0:8080", "--workers", "2", "--access-logfile", "-", "app.web:app"]
