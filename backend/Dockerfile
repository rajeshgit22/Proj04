FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    HF_HOME=/app/huggingface
WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends build-essential \
    && rm -rf /var/lib/apt/lists/*
COPY backend/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir --upgrade pip && pip install --no-cache-dir -r requirements.txt
COPY backend/ ./
COPY Datasets/Dataset/Data/*.pdf ./data/policies/

# The index is built into the image so the API starts without needing a notebook run.
RUN python build_index.py

EXPOSE 7860
CMD ["gunicorn", "--workers=1", "--timeout=120", "--bind=0.0.0.0:7860", "app:app"]
