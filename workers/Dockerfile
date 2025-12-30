FROM python:3.10-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY workers/requirements.txt /app/workers/
RUN pip install --no-cache-dir -r /app/workers/requirements.txt

# Copy shared modules
COPY shared /app/shared

# Copy models
COPY models /app/models

# Copy worker code
COPY workers /app/workers

# Create uploads directory
RUN mkdir -p /app/uploads

# Environment variables
ENV PYTHONUNBUFFERED=1

# Download models on build (to avoid downloading on each container start)
ARG MODEL_TYPE
ENV MODEL_TYPE=${MODEL_TYPE}

# Pre-download the model weights during build
RUN python -c "import torch; import torchvision.models as models; \
    model_map = { \
        'resnet18': models.resnet18, \
        'mobilenet_v2': models.mobilenet_v2, \
        'squeezenet': models.squeezenet1_1, \
        'shufflenet': models.shufflenet_v2_x0_5, \
        'efficientnet_b0': models.efficientnet_b0 \
    }; \
    model_fn = model_map.get('${MODEL_TYPE}'); \
    model_fn(pretrained=True) if model_fn else None"

# Run worker
CMD ["python", "workers/worker.py"]
