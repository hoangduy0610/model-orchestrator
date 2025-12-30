# Model Orchestrator

## Architecture

```
┌─────────────┐      ┌─────────┐      ┌──────────────┐
│  Flask API  │─────▶│  Redis  │◀────▶│ Model Worker │
│ (Orchestr.) │      │  Queue  │      │   (x5)       │
└─────────────┘      └─────────┘      └──────────────┘
      │                                        │
      ▼                                        ▼
┌─────────────┐                     ┌──────────────────┐
│ PostgreSQL  │◀────────────────────│ Process & Save   │
│  Database   │                     │     Results      │
└─────────────┘                     └──────────────────┘
```

## Components

- **Flask API**: Nhận request, đưa job vào queue, trả về job_id
- **Redis Queue**: Message broker cho async processing
- **PostgreSQL**: Lưu trữ job status và results
- **5 Model Workers**: Xử lý ảnh với các models khác nhau
  - Model 1: ResNet18
  - Model 2: MobileNetV2
  - Model 3: SqueezeNet
  - Model 4: ShuffleNet
  - Model 5: EfficientNet-B0

## API Endpoints

### 1. Submit Image Processing Job
```
POST /api/process
Content-Type: multipart/form-data

Parameters:
- image: file (required)
- model_type: string (required) - one of: resnet18, mobilenet_v2, squeezenet, shufflenet, efficientnet_b0

Response:
{
  "job_id": "uuid",
  "status": "queued",
  "message": "Job submitted successfully"
}
```

### 2. Get Jobs List and Results
```
GET /api/jobs?status=all&limit=50&offset=0

Parameters:
- status: string (optional) - filter by status: all, queued, processing, completed, failed
- limit: int (optional) - default 50
- offset: int (optional) - default 0

Response:
{
  "total": 100,
  "jobs": [
    {
      "job_id": "uuid",
      "model_type": "resnet18",
      "status": "completed",
      "created_at": "2025-12-30T10:00:00Z",
      "completed_at": "2025-12-30T10:00:05Z",
      "result": {
        "predictions": [...],
        "confidence": 0.95
      }
    }
  ]
}
```

### 3. Get Single Job Status
```
GET /api/jobs/{job_id}

Response:
{
  "job_id": "uuid",
  "model_type": "resnet18",
  "status": "completed",
  "created_at": "2025-12-30T10:00:00Z",
  "completed_at": "2025-12-30T10:00:05Z",
  "result": {...},
  "error": null
}
```

## Setup & Run

1. Copy environment file:
```bash
cp .env.example .env
```

2. Build and start all services:
```bash
docker-compose up --build
```

3. API will be available at: `http://localhost:5000`

## Development

### Run tests:
```bash
docker-compose exec api pytest
```

### View logs:
```bash
docker-compose logs -f [service_name]
```

### Scale workers:
```bash
docker-compose up --scale worker_1=3 -d
```

## Technologies

- **Flask**: REST API framework
- **PostgreSQL**: Relational database
- **Redis**: Message queue
- **PyTorch**: ML/DL framework cho các models
- **Docker & Docker Compose**: Containerization
