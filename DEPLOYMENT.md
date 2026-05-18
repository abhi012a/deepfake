# Deployment Guide

Complete guide for deploying the Deepfake Detection Application to production environments.

## Table of Contents
1. [Local Development](#local-development)
2. [Docker Deployment](#docker-deployment)
3. [Cloud Deployment](#cloud-deployment)
4. [Performance Optimization](#performance-optimization)
5. [Monitoring & Logging](#monitoring--logging)
6. [Security Hardening](#security-hardening)

---

## Local Development

### Prerequisites
- Python 3.8+
- Git
- FFmpeg
- Virtual environment tool

### Setup Steps

1. **Clone repository**
```bash
git clone <repository-url>
cd deepfake
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
cd backend
pip install -r requirements.txt
cd ..
```

4. **Configure settings**
```bash
# Edit backend/config.py for your environment
nano backend/config.py
```

5. **Run backend server**
```bash
cd backend
python main.py
```

6. **Run frontend (new terminal)**
```bash
cd frontend
python -m http.server 8000
```

7. **Access application**
```
http://localhost:8000
```

---

## Docker Deployment

### Build Docker Image

Create `Dockerfile` in project root:

```dockerfile
FROM python:3.9-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    ffmpeg \
    libsm6 \
    libxext6 \
    libxrender-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy requirements
COPY backend/requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY backend/ .

# Create uploads directory
RUN mkdir -p uploads/temp

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/health')"

# Run application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Build and Run

```bash
# Build image
docker build -t deepfake-detector:latest .

# Run container
docker run -p 8000:8000 \
  -v $(pwd)/uploads:/app/uploads \
  -e MODEL_DEVICE=cpu \
  deepfake-detector:latest
```

### Docker Compose

Create `docker-compose.yml`:

```yaml
version: '3.8'

services:
  backend:
    build: .
    ports:
      - "8000:8000"
    volumes:
      - ./uploads:/app/uploads
      - ./logs:/app/logs
    environment:
      - MODEL_DEVICE=cpu
      - DEBUG=false
      - CORS_ORIGINS=https://yourdomain.com
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  frontend:
    image: node:16-alpine
    working_dir: /app
    volumes:
      - ./frontend:/app
      - /app/node_modules
    ports:
      - "3000:3000"
    command: python -m http.server 3000
    depends_on:
      - backend
    restart: unless-stopped
```

Run with:
```bash
docker-compose up -d
```

---

## Cloud Deployment

### AWS EC2

1. **Launch EC2 Instance**
   - AMI: Ubuntu 20.04 LTS
   - Instance type: t3.large (minimum)
   - Storage: 50GB SSD
   - Security group: Allow ports 80, 443, 8000

2. **Install Dependencies**
```bash
sudo apt-get update
sudo apt-get install -y python3-pip python3-venv ffmpeg git nginx

git clone <repository-url>
cd deepfake
python3 -m venv venv
source venv/bin/activate
pip install -r backend/requirements.txt
```

3. **Configure Nginx Reverse Proxy**
```nginx
server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

4. **Setup Systemd Service**
```ini
[Unit]
Description=Deepfake Detection Service
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/deepfake
ExecStart=/home/ubuntu/deepfake/venv/bin/python main.py
Restart=on-failure
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable: `sudo systemctl enable deepfake-detector`

### Heroku Deployment

1. **Create `Procfile`**
```
web: cd backend && uvicorn main:app --host 0.0.0.0 --port $PORT
```

2. **Create `runtime.txt`**
```
python-3.9.13
```

3. **Deploy**
```bash
heroku create deepfake-detector
git push heroku main
heroku open
```

### Google Cloud Run

```bash
# Build and deploy
gcloud run deploy deepfake-detector \
  --source . \
  --platform managed \
  --region us-central1 \
  --memory 4Gi \
  --timeout 600
```

---

## Performance Optimization

### GPU Acceleration

1. **Install CUDA**
```bash
# NVIDIA CUDA Toolkit
nvidia-smi  # Verify GPU
```

2. **Update config.py**
```python
MODEL_DEVICE = "cuda"
```

3. **Install GPU PyTorch**
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

### Caching

Implement Redis for model caching:

```python
import redis
from functools import wraps

redis_client = redis.Redis(host='localhost', port=6379)

def cache_result(timeout=3600):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            key = f"{func.__name__}:{str(args)}:{str(kwargs)}"
            result = redis_client.get(key)
            if result:
                return json.loads(result)
            result = func(*args, **kwargs)
            redis_client.setex(key, timeout, json.dumps(result))
            return result
        return wrapper
    return decorator
```

### Batch Processing

```python
from concurrent.futures import ThreadPoolExecutor

def batch_analyze(files, max_workers=4):
    """Process multiple files concurrently"""
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        results = list(executor.map(analyze_image, files))
    return results
```

### Model Quantization

```python
import torch
from torch.quantization import quantize_dynamic

model = quantize_dynamic(
    model,
    {torch.nn.Linear},
    dtype=torch.qint8
)
```

---

## Monitoring & Logging

### Application Logging

```python
import logging
from logging.handlers import RotatingFileHandler

logger = logging.getLogger(__name__)
handler = RotatingFileHandler(
    'app.log',
    maxBytes=10485760,  # 10MB
    backupCount=10
)
formatter = logging.Formatter(
    '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
handler.setFormatter(formatter)
logger.addHandler(handler)
```

### Prometheus Metrics

```python
from prometheus_client import Counter, Histogram, start_http_server

analysis_counter = Counter('analysis_total', 'Total analyses', ['type'])
analysis_duration = Histogram('analysis_duration_seconds', 'Analysis duration')

@app.post("/analyze/image")
async def analyze_image(file: UploadFile):
    with analysis_duration.time():
        # Analysis code
        analysis_counter.labels(type='image').inc()
```

### Error Tracking

```python
import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration

sentry_sdk.init(
    dsn="https://<key>@sentry.io/<project>",
    integrations=[FastApiIntegration()]
)
```

---

## Security Hardening

### API Security

1. **Add Authentication**
```python
from fastapi.security import HTTPBearer, HTTPAuthCredentials

security = HTTPBearer()

@app.post("/analyze/image")
async def analyze_image(file: UploadFile, credentials: HTTPAuthCredentials = Depends(security)):
    if not verify_token(credentials.credentials):
        raise HTTPException(status_code=403, detail="Invalid token")
    # Analysis code
```

2. **Rate Limiting**
```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.post("/analyze/image")
@limiter.limit("5/minute")
async def analyze_image(file: UploadFile):
    pass
```

3. **HTTPS/TLS**
```python
# Use SSL certificates
uvicorn.run(
    app,
    host="0.0.0.0",
    port=443,
    ssl_keyfile="/path/to/key.pem",
    ssl_certfile="/path/to/cert.pem"
)
```

### Input Validation

```python
from pydantic import BaseModel, FileUrl, validator

class AnalysisRequest(BaseModel):
    file_url: FileUrl
    
    @validator('file_url')
    def validate_file(cls, v):
        # Additional validation
        if not v.endswith(('.jpg', '.png', '.mp4')):
            raise ValueError('Invalid file type')
        return v
```

### Environment Configuration

Use `.env` file:
```bash
API_KEY=your_secret_key
DATABASE_URL=postgres://...
SENTRY_DSN=https://...
DEBUG=false
```

### Infrastructure Security

1. **Firewall Rules**
```bash
# Allow only HTTPS
sudo ufw default deny incoming
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
```

2. **SSL Certificate (Let's Encrypt)**
```bash
sudo apt-get install certbot python3-certbot-nginx
sudo certbot certonly --nginx -d yourdomain.com
```

3. **Backup Strategy**
```bash
# Daily backup
0 2 * * * tar -czf /backup/deepfake-$(date +\%Y\%m\%d).tar.gz /app
```

---

## Maintenance Checklist

- [ ] Update dependencies monthly
- [ ] Monitor API logs weekly
- [ ] Review performance metrics
- [ ] Update ML model quarterly
- [ ] Security audits bi-annually
- [ ] Backup database daily
- [ ] Update SSL certificates
- [ ] Monitor disk space
- [ ] Test disaster recovery
- [ ] Review and update security policies

---

## Troubleshooting

### High Memory Usage
- Reduce `BATCH_SIZE` in config
- Use model quantization
- Implement caching

### Slow Response Times
- Enable GPU acceleration
- Reduce frame analysis count
- Implement async processing

### Model Load Failures
- Check internet connection
- Verify Hugging Face token
- Check disk space
- Review logs

### CORS Errors
- Update `CORS_ORIGINS` in config
- Check frontend origin
- Verify proxy configuration

---

## Contact & Support

For deployment issues:
1. Check logs: `tail -f deepfake_detection.log`
2. Review API_DOCUMENTATION.md
3. Check README.md troubleshooting section
4. Contact development team

---

**Last Updated**: January 2026
**Version**: 1.0.0
