# Build the AeroTrace A(Q)I Attribution API backend image.
FROM python:3.11-slim

WORKDIR /app

# Install dependencies first
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

ENV PYTHONUNBUFFERED=1
ENV POSTGRES_HOST=db

EXPOSE 8000

# Serve the FastAPI app via uvicorn on port 8000
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
