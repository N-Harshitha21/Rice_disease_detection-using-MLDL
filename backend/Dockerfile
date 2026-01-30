# Use Python 3.9 slim image optimized for Cloud Run
FROM python:3.9-slim

# Set working directory
WORKDIR /app

# Install system dependencies for TensorFlow
RUN apt-get update && apt-get install -y \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY app.py .
COPY rice_emergency_model.h5 .
COPY class_names_emergency.json .

# Create non-root user for security
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# Cloud Run uses PORT environment variable
ENV PORT=8080
ENV FLASK_ENV=production
ENV TF_CPP_MIN_LOG_LEVEL=2
ENV PYTHONUNBUFFERED=1
ENV TF_ENABLE_ONEDNN_OPTS=0
ENV PYTHONPATH=/app

# Expose the port that Cloud Run expects
EXPOSE 8080

# Use Gunicorn for production WSGI server (no preload for TensorFlow compatibility)
CMD gunicorn --bind 0.0.0.0:8080 --workers 1 --threads 4 --timeout 600 app:app