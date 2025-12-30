# Architecture Design

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         Client Application                       │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ HTTP POST /api/process
                             │ (image + model_type)
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Flask API (Orchestrator)                    │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ 1. Validate request                                       │  │
│  │ 2. Save image to disk                                     │  │
│  │ 3. Create job record in PostgreSQL (status: queued)      │  │
│  │ 4. Push job to Redis Queue                               │  │
│  │ 5. Return job_id to client                               │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ Job Message
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                         Redis Queue                              │
│                  (Message Broker)                                │
│                                                                  │
│  Queue: [Job1, Job2, Job3, ...]                                 │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ BLPOP (blocking)
                             ▼
┌────────────────────────────────────────────────────────────────┐
│                        Model Workers                            │
│                                                                 │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐        │
│  │   Worker 1   │  │   Worker 2   │  │   Worker 3   │  ...   │
│  │  ResNet18    │  │  MobileNet   │  │  SqueezeNet  │        │
│  │              │  │              │  │              │        │
│  │ 1. Get job   │  │ 1. Get job   │  │ 1. Get job   │        │
│  │ 2. Update DB │  │ 2. Update DB │  │ 2. Update DB │        │
│  │    (processing)│ │   (processing)│ │   (processing)│       │
│  │ 3. Load model│  │ 3. Load model│  │ 3. Load model│        │
│  │ 4. Process   │  │ 4. Process   │  │ 4. Process   │        │
│  │ 5. Update DB │  │ 5. Update DB │  │ 5. Update DB │        │
│  │    (completed)│ │   (completed)│ │   (completed)│        │
│  └──────────────┘  └──────────────┘  └──────────────┘        │
└────────────────────────────┬───────────────────────────────────┘
                             │
                             │ Update job status & result
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      PostgreSQL Database                         │
│                                                                  │
│  Table: processing_jobs                                         │
│  ┌──────────┬────────────┬──────────┬──────────┬─────────────┐ │
│  │ job_id   │ model_type │  status  │  result  │  timestamps │ │
│  ├──────────┼────────────┼──────────┼──────────┼─────────────┤ │
│  │ uuid-1   │ resnet18   │ completed│  {...}   │  ...        │ │
│  │ uuid-2   │ mobilenet  │ processing│  null   │  ...        │ │
│  │ uuid-3   │ squeezenet │ queued   │  null    │  ...        │ │
│  └──────────┴────────────┴──────────┴──────────┴─────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

## Components

### 1. Flask API (Orchestrator)
**Responsibilities:**
- Receive HTTP requests from clients
- Validate input (image format, model type)
- Store uploaded images
- Create job records in database
- Enqueue jobs to Redis
- Provide query endpoints for job status and results

**Endpoints:**
- `POST /api/process` - Submit new job
- `GET /api/jobs` - List all jobs (with filtering)
- `GET /api/jobs/{job_id}` - Get specific job
- `GET /api/stats` - Get statistics
- `GET /health` - Health check

**Technology:**
- Flask (web framework)
- Gunicorn (WSGI server)
- SQLAlchemy (ORM)

### 2. Redis Queue
**Responsibilities:**
- Act as message broker between API and workers
- Ensure FIFO processing (first-in-first-out)
- Provide blocking dequeue for workers
- Decoupling between job submission and processing

**Benefits:**
- Asynchronous processing
- Load balancing across workers
- Reliability (persists jobs)
- Simple and fast

### 3. PostgreSQL Database
**Responsibilities:**
- Store job metadata and status
- Store processing results
- Provide query capabilities for API
- Track worker assignments and retry counts

**Schema:**
```sql
processing_jobs:
  - job_id (PK)
  - model_type
  - status (queued/processing/completed/failed)
  - image_path
  - result (JSON)
  - error_message
  - timestamps (created_at, started_at, completed_at)
  - worker_name
  - retry_count
```

### 4. Model Workers
**Responsibilities:**
- Listen to Redis queue for new jobs
- Load and run ML models
- Process images
- Update database with results
- Handle errors and retries

**Features:**
- Pre-loaded models (ready to process)
- Each worker dedicated to one model type
- Can scale horizontally
- Automatic retry on failure

**Models:**
1. ResNet18 - Deep residual network
2. MobileNetV2 - Lightweight mobile-optimized
3. SqueezeNet - Compact CNN
4. ShuffleNet - Efficient channel shuffle
5. EfficientNet-B0 - Balanced efficiency

## Data Flow

### Submission Flow:
```
1. Client uploads image + model_type
   ↓
2. API validates and saves image
   ↓
3. API creates DB record (status: queued)
   ↓
4. API pushes to Redis queue
   ↓
5. API returns job_id to client immediately
```

### Processing Flow:
```
1. Worker blocks waiting on Redis queue
   ↓
2. Job arrives, worker dequeues it
   ↓
3. Worker updates DB (status: processing)
   ↓
4. Worker loads image and runs model
   ↓
5. Worker saves result to DB (status: completed)
   ↓
6. Worker goes back to waiting
```

### Query Flow:
```
1. Client queries /api/jobs/{job_id}
   ↓
2. API queries PostgreSQL
   ↓
3. API returns job status + result
```

## Design Decisions

### Why Pre-running Containers vs On-Demand?

**Chosen: Pre-running Containers**

**Pros:**
- ✅ Lower latency (no container startup time)
- ✅ Predictable resource usage
- ✅ Better for production
- ✅ Easier monitoring and debugging
- ✅ Models already loaded in memory
- ✅ Can scale workers easily

**Cons:**
- ❌ Always consuming memory (even idle)
- ❌ ~5GB total RAM for all 5 workers

**On-Demand Alternative:**
- Would save memory when idle
- But adds 10-30s startup latency per request
- Complex orchestration needed
- Harder to debug and monitor

**Verdict:** Pre-running is better for production workloads with consistent traffic.

### Why Queue-Based Architecture?

**Benefits:**
1. **Decoupling**: API and workers are independent
2. **Reliability**: Jobs persisted in queue
3. **Load Balancing**: Workers pull at their own pace
4. **Scalability**: Easy to add more workers
5. **Sequential Processing**: Queue ensures one-at-a-time processing as requested
6. **Retry Logic**: Failed jobs can be re-queued

### Why Redis vs RabbitMQ?

**Redis chosen because:**
- Simpler setup and configuration
- Lower resource footprint
- Sufficient for this use case
- Built-in persistence
- Familiar to most developers

**RabbitMQ would be better for:**
- Complex routing rules
- Very high throughput
- Advanced features (dead letter queues, etc.)

### Why PostgreSQL vs MongoDB?

**PostgreSQL chosen because:**
- Structured data with clear schema
- Need for ACID transactions
- Good querying capabilities
- Better for filtering and pagination

**MongoDB would be better for:**
- Truly unstructured data
- Flexible schema evolution
- Document-oriented data

## Scalability Considerations

### Horizontal Scaling:

**API:**
```bash
# Scale API behind load balancer
docker-compose up --scale api=3 -d
```

**Workers:**
```bash
# Scale specific model worker
docker-compose up --scale worker_1=3 -d

# Scale all workers
docker-compose up --scale worker_1=2 --scale worker_2=2 ... -d
```

### Resource Limits:

Each worker container is limited to:
- 1 CPU core
- 1GB RAM

Can be adjusted in docker-compose.yml:
```yaml
deploy:
  resources:
    limits:
      cpus: '2'
      memory: 2G
```

### Performance Optimization:

1. **Model Loading**: Pre-download models during Docker build
2. **Image Storage**: Use volume mounts for persistent storage
3. **Database**: Add indexes on frequently queried fields
4. **Caching**: Use Redis for frequently accessed results
5. **Connection Pooling**: SQLAlchemy handles DB connection pooling

## Security Considerations

1. **File Upload Validation**:
   - File type checking
   - Size limits (10MB)
   - Filename sanitization

2. **Database**:
   - Credentials in environment variables
   - Not exposed to public network

3. **API**:
   - Input validation
   - Error handling without exposing internals

**For Production:**
- Add authentication (JWT tokens)
- Add HTTPS/TLS
- Rate limiting
- Input sanitization
- CORS configuration
- API key management

## Future Enhancements

1. **Authentication & Authorization**
2. **Result Caching** (Redis)
3. **Webhook Notifications** when job completes
4. **Batch Processing** multiple images
5. **Custom Models** upload and deployment
6. **GPU Support** for faster inference
7. **Model Versioning**
8. **A/B Testing** between models
9. **Metrics & Monitoring** (Prometheus/Grafana)
10. **Rate Limiting** per user/API key
