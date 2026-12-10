FROM python:3.12-slim

# tesseract = the OCR engine that reads scanned PDFs
RUN apt-get update && apt-get install -y --no-install-recommends \
        tesseract-ocr tesseract-ocr-eng tesseract-ocr-hin tesseract-ocr-pan \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
# download the embedding model into the image so the first request is fast
RUN python download_model.py

ENV OMP_THREAD_LIMIT=1 \
    OCR_LANG=eng \
    OCR_DPI=150 \
    OCR_MAX_PAGES=6 \
    PYTHONUNBUFFERED=1

# Render sets $PORT automatically
CMD gunicorn app:app --bind 0.0.0.0:${PORT:-10000} --workers 1 --threads 2 --timeout 900 --worker-tmp-dir /dev/shm
