FROM python:3.10-slim

WORKDIR /app

# Install minimal system dependencies and add curl for healthchecks
RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Expose port 8000 (Internal)
EXPOSE 8000

# Set environment variables
ENV MASTER_PASSWORD=change_me_in_production
ENV PORT=8000
ENV HOST=0.0.0.0

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
  CMD curl -fsS http://localhost:8000/health || exit 1

CMD ["python", "main.py"]
