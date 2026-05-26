FROM python:3.11-slim

WORKDIR /app

# Install system deps (needed for DuckDB native extension)
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy only what's needed for the install
COPY pyproject.toml .
COPY sql_tutor/ ./sql_tutor/

# Install the app and all dependencies
RUN pip install --no-cache-dir -e .

# Railway injects $PORT at runtime; default to 8000 locally
ENV PORT=8000

EXPOSE $PORT

CMD python -m textual serve sql_tutor/app.py:SQLTutorApp --port $PORT --host 0.0.0.0
