FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 QT_QPA_PLATFORM=offscreen
RUN apt-get update \
    && apt-get install -y --no-install-recommends musescore3 fonts-dejavu-core \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY pyproject.toml .
COPY app app
RUN pip install --no-cache-dir .
COPY frontend frontend
RUN adduser --system --uid 10001 --group appuser \
    && mkdir -p /tmp/midi-sheet-music /tmp/runtime \
    && chown -R appuser:appuser /tmp/midi-sheet-music /tmp/runtime
USER 10001
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
