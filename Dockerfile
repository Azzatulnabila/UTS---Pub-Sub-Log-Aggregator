FROM python:3.11-slim

WORKDIR /app

# Buat virtual environment
RUN python -m venv /app/venv
ENV PATH="/app/venv/bin:$PATH"

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code
COPY src/ ./src/
RUN mkdir -p data

EXPOSE 8080

CMD ["python", "-m", "src.main"]
