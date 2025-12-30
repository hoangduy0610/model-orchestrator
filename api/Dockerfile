FROM python:3.10-slim

WORKDIR /app

# Install dependencies
COPY api/requirements.txt /app/api/
RUN pip install --no-cache-dir -r /app/api/requirements.txt

# Copy shared modules
COPY shared /app/shared

# Copy API code
COPY api /app/api

# Create uploads directory
RUN mkdir -p /app/uploads

# Expose port
EXPOSE 5000

# Environment variables
ENV PYTHONUNBUFFERED=1
ENV FLASK_APP=api/app.py

# Run with gunicorn for production
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "4", "--timeout", "120", "api.app:app"]
