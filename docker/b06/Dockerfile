# Preparation-only image recipe. Build only from a separately reviewed staged context.
# Pass only an owner-reviewed immutable digest for the official Python image.
ARG BASE_IMAGE_DIGEST
FROM python@sha256:${BASE_IMAGE_DIGEST}
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src PIP_NO_INDEX=1 PIP_DISABLE_PIP_VERSION_CHECK=1
COPY requirements/public-dev.txt /offline/public-dev.txt
COPY wheelhouse/ /offline/wheelhouse/
RUN --network=none python -m pip --isolated install --no-index --no-cache-dir --ignore-installed \
    --only-binary=:all: --require-hashes --find-links=/offline/wheelhouse \
    -r /offline/public-dev.txt && python -m pip check && rm -rf /offline
COPY src/ /app/src/
COPY scripts/__init__.py scripts/prepare_b06_qualification.py /app/scripts/
COPY LICENSE /app/LICENSE
USER 10001:10001
ENTRYPOINT ["python", "-m", "scripts.prepare_b06_qualification"]
