FROM python:3.10-slim

WORKDIR /workspace

# Install system deps
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Copy backend requirements and install
COPY backend/requirements.txt /workspace/backend/requirements.txt
RUN python3 -m pip install --upgrade pip && pip install -r /workspace/backend/requirements.txt

# Copy entire repository into the image so the `backend` package is available
COPY . /workspace

ENV PYTHONPATH=/workspace
ENV PYTHONUNBUFFERED=1
EXPOSE 8000

CMD ["uvicorn", "backend.app:app", "--host", "0.0.0.0", "--port", "8000"]
