FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    libglib2.0-0 \
    libgl1 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY configs/ configs/
COPY charttrap/ charttrap/
COPY tests/ tests/
COPY pytest.ini .

CMD ["python", "-m", "charttrap", "all", "--n", "150", "--seed", "42", "--dry-run"]
