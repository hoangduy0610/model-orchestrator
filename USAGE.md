# Hướng dẫn sử dụng Model Orchestrator

## Khởi động hệ thống

### Trên Windows:
```bash
# Copy file environment
copy .env.example .env

# Khởi động
start.bat
```

### Trên Linux/Mac:
```bash
# Copy file environment
cp .env.example .env

# Cấp quyền thực thi
chmod +x start.sh

# Khởi động
./start.sh
```

Hoặc dùng Docker Compose trực tiếp:
```bash
docker-compose up --build -d
```

## Kiểm tra trạng thái

```bash
# Xem logs của API
docker-compose logs -f api

# Xem logs của worker
docker-compose logs -f worker_1
docker-compose logs -f worker_2

# Kiểm tra các container đang chạy
docker-compose ps

# Health check
curl http://localhost:5000/health
```

## Test API

### 1. Tạo ảnh test:
```bash
python create_test_image.py
```

### 2. Cài đặt dependencies để test:
```bash
pip install -r test_requirements.txt
```

### 3. Test API với ảnh:
```bash
python test_api.py test_image.jpg
```

## Sử dụng API

### 1. Submit job xử lý ảnh

**Endpoint:** `POST /api/process`

**cURL Example:**
```bash
curl -X POST http://localhost:5000/api/process \
  -F "image=@test_image.jpg" \
  -F "model_type=resnet18"
```

**Python Example:**
```python
import requests

with open('test_image.jpg', 'rb') as f:
    files = {'image': f}
    data = {'model_type': 'resnet18'}
    response = requests.post('http://localhost:5000/api/process', 
                           files=files, data=data)
    result = response.json()
    job_id = result['job_id']
    print(f"Job ID: {job_id}")
```

**Model Types:** 
- `resnet18`
- `mobilenet_v2`
- `squeezenet`
- `shufflenet`
- `efficientnet_b0`

**Response:**
```json
{
  "job_id": "123e4567-e89b-12d3-a456-426614174000",
  "status": "queued",
  "message": "Job submitted successfully"
}
```

### 2. Lấy kết quả của 1 job

**Endpoint:** `GET /api/jobs/{job_id}`

**cURL Example:**
```bash
curl http://localhost:5000/api/jobs/123e4567-e89b-12d3-a456-426614174000
```

**Response:**
```json
{
  "job_id": "123e4567-e89b-12d3-a456-426614174000",
  "model_type": "resnet18",
  "status": "completed",
  "image_path": "/app/uploads/123e4567-e89b-12d3-a456-426614174000.jpg",
  "created_at": "2025-12-30T10:00:00.000000",
  "started_at": "2025-12-30T10:00:01.000000",
  "completed_at": "2025-12-30T10:00:05.000000",
  "result": {
    "model_type": "resnet18",
    "predictions": [
      {
        "class_id": 281,
        "confidence": 0.95
      },
      {
        "class_id": 285,
        "confidence": 0.03
      }
    ],
    "device": "cpu",
    "processing_time_seconds": 3.456,
    "worker_name": "worker_resnet18"
  },
  "error_message": null,
  "worker_name": "worker_resnet18",
  "retry_count": 0
}
```

### 3. Lấy danh sách tất cả jobs

**Endpoint:** `GET /api/jobs`

**Query Parameters:**
- `status` (optional): `all`, `queued`, `processing`, `completed`, `failed`
- `limit` (optional): số lượng kết quả (default: 50)
- `offset` (optional): offset cho pagination (default: 0)
- `model_type` (optional): filter theo model type

**cURL Examples:**
```bash
# Lấy tất cả jobs
curl http://localhost:5000/api/jobs

# Lấy jobs đã hoàn thành
curl http://localhost:5000/api/jobs?status=completed

# Lấy jobs của model resnet18
curl http://localhost:5000/api/jobs?model_type=resnet18

# Pagination
curl http://localhost:5000/api/jobs?limit=10&offset=20
```

**Response:**
```json
{
  "total": 100,
  "limit": 50,
  "offset": 0,
  "jobs": [
    {
      "job_id": "...",
      "model_type": "resnet18",
      "status": "completed",
      "created_at": "2025-12-30T10:00:00.000000",
      "result": {...}
    }
  ]
}
```

### 4. Lấy thống kê

**Endpoint:** `GET /api/stats`

**cURL Example:**
```bash
curl http://localhost:5000/api/stats
```

**Response:**
```json
{
  "total": 150,
  "queued": 5,
  "processing": 2,
  "completed": 140,
  "failed": 3,
  "queue_length": 5,
  "by_model": {
    "resnet18": 30,
    "mobilenet_v2": 28,
    "squeezenet": 32,
    "shufflenet": 29,
    "efficientnet_b0": 31
  }
}
```

## Monitoring

### Xem database trực tiếp:
```bash
docker-compose exec db psql -U postgres -d model_orchestrator

# Query jobs
SELECT job_id, model_type, status, created_at FROM processing_jobs ORDER BY created_at DESC LIMIT 10;
```

### Xem Redis queue:
```bash
docker-compose exec redis redis-cli

# Check queue length
LLEN image_processing_queue

# View queued jobs
LRANGE image_processing_queue 0 -1
```

## Scale Workers

Nếu muốn scale workers để xử lý nhanh hơn:

```bash
# Scale worker 1 lên 3 instances
docker-compose up --scale worker_1=3 -d

# Scale tất cả workers
docker-compose up --scale worker_1=2 --scale worker_2=2 --scale worker_3=2 --scale worker_4=2 --scale worker_5=2 -d
```

## Troubleshooting

### 1. Container không start:
```bash
# Xem logs
docker-compose logs api
docker-compose logs worker_1

# Restart service
docker-compose restart api
```

### 2. Job bị stuck ở trạng thái "queued":
- Check worker logs: `docker-compose logs -f worker_1`
- Check Redis: `docker-compose exec redis redis-cli LLEN image_processing_queue`

### 3. Job failed:
- Xem error message trong response của `/api/jobs/{job_id}`
- Check worker logs

### 4. Clear database và restart:
```bash
docker-compose down -v
docker-compose up --build -d
```

## Stop hệ thống

```bash
# Stop và giữ data
docker-compose stop

# Stop và xóa containers (giữ volumes/data)
docker-compose down

# Stop và xóa tất cả (bao gồm volumes/data)
docker-compose down -v
```
