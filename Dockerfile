FROM python:3.12-slim AS builder

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
 && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --user --no-cache-dir -r requirements.txt


FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
 && rm -rf /var/lib/apt/lists/* \
 && useradd -m -u 1000 rize

COPY --from=builder /root/.local /home/rize/.local
ENV PATH=/home/rize/.local/bin:$PATH \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

COPY --chown=rize:rize src ./src
COPY --chown=rize:rize logs ./logs

USER rize

EXPOSE 8080

CMD ["python", "-m", "src.main"]
