"""
Deployment Guide for HoneyPot Agentic System
"""

DEPLOYMENT_GUIDE = """
# HoneyPot Agentic System - Deployment Guide

## Table of Contents
1. Local Development
2. Docker Deployment
3. Kubernetes Deployment
4. Cloud Deployment (AWS, GCP, Azure)
5. Production Hardening
6. Monitoring & Logging

---

## 1. Local Development Setup

### Requirements
- Python 3.8+
- pip/conda
- Git

### Installation Steps

```bash
# Clone project
cd /home/thakuranshu/Desktop/HoneyPot

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\\Scripts\\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your settings

# Run development server
python main.py
```

Server runs on http://localhost:5000

---

## 2. Docker Deployment

### Single Container

```bash
# Build image
docker build -t honeypot-api:latest .

# Run container
docker run -p 5000:5000 \\
  -e OPENAI_API_KEY=your-key \\
  -e SECRET_API_KEY=your-secret \\
  honeypot-api:latest

# View logs
docker logs <container-id>
```

### Docker Compose

```bash
# Create .env file with your settings
cp .env.example .env
# Edit .env

# Start services
docker-compose up -d

# Stop services
docker-compose down

# View logs
docker-compose logs -f honeypot-api
```

### Docker Registry Deployment

```bash
# Tag image
docker tag honeypot-api:latest your-registry/honeypot-api:latest

# Push to registry
docker push your-registry/honeypot-api:latest

# Pull and run
docker pull your-registry/honeypot-api:latest
docker run -p 5000:5000 your-registry/honeypot-api:latest
```

---

## 3. Kubernetes Deployment

### Prerequisites
- kubectl installed
- Kubernetes cluster (EKS, GKE, AKS, or local Kind/Minikube)
- Docker registry access

### Deployment Steps

```bash
# Create namespace
kubectl create namespace honeypot

# Create secrets
kubectl create secret generic honeypot-secrets \\
  --from-literal=api-key=your-secret-key \\
  --from-literal=openai-key=your-openai-key \\
  -n honeypot

# Deploy application
kubectl apply -f kubernetes.yaml -n honeypot

# Check deployment status
kubectl get pods -n honeypot
kubectl get svc -n honeypot

# Scale replicas
kubectl scale deployment honeypot-api --replicas=5 -n honeypot

# View logs
kubectl logs -f deployment/honeypot-api -n honeypot

# Port forward for testing
kubectl port-forward svc/honeypot-api-service 8000:80 -n honeypot
```

### Auto-scaling

```bash
# Create HPA (Horizontal Pod Autoscaler)
kubectl autoscale deployment honeypot-api \\
  --min=3 --max=10 \\
  --cpu-percent=70 \\
  -n honeypot

# Check HPA status
kubectl get hpa -n honeypot
```

---

## 4. Cloud Deployment

### AWS (ECS/EKS)

**ECS Deployment:**
```bash
# Create ECR repository
aws ecr create-repository --repository-name honeypot-api

# Build and push
docker build -t honeypot-api .
docker tag honeypot-api:latest <account>.dkr.ecr.<region>.amazonaws.com/honeypot-api:latest
aws ecr get-login-password --region <region> | docker login --username AWS --password-stdin <account>.dkr.ecr.<region>.amazonaws.com
docker push <account>.dkr.ecr.<region>.amazonaws.com/honeypot-api:latest

# Create ECS task definition and service via AWS Console or CLI
```

**EKS Deployment:**
```bash
# Create EKS cluster
eksctl create cluster --name honeypot --region us-east-1

# Deploy to EKS
kubectl apply -f kubernetes.yaml
```

### Google Cloud (GCP)

```bash
# Authenticate
gcloud auth login

# Build and push to GCR
gcloud builds submit --tag gcr.io/<project-id>/honeypot-api

# Deploy to Cloud Run
gcloud run deploy honeypot-api \\
  --image gcr.io/<project-id>/honeypot-api \\
  --platform managed \\
  --region us-central1 \\
  --set-env-vars OPENAI_API_KEY=your-key,SECRET_API_KEY=your-secret
```

### Azure

```bash
# Authenticate
az login

# Create container registry
az acr create --resource-group myResourceGroup --name myregistry --sku Basic

# Build and push
az acr build --registry myregistry --image honeypot-api:latest .

# Deploy to Azure Container Instances
az container create \\
  --resource-group myResourceGroup \\
  --name honeypot-api \\
  --image myregistry.azurecr.io/honeypot-api:latest \\
  --ports 5000 \\
  --environment-variables OPENAI_API_KEY=your-key SECRET_API_KEY=your-secret
```

---

## 5. Production Hardening

### Security

**Environment Variables**
```bash
# Never hardcode secrets
export SECRET_API_KEY=$(python -c 'import secrets; print(secrets.token_urlsafe(32))')
export OPENAI_API_KEY=your-secure-key-from-vault
```

**API Key Rotation**
```bash
# Generate new key
python -c "import secrets; print(secrets.token_urlsafe(32))"

# Update in secret manager (AWS Secrets Manager, Azure Key Vault, etc.)
# Restart services with new key
```

**Rate Limiting (with reverse proxy)**
```nginx
# Add to nginx config
limit_req_zone $binary_remote_addr zone=api_limit:10m rate=100r/m;

location /api/ {
    limit_req zone=api_limit burst=10 nodelay;
    proxy_pass http://honeypot-api:5000;
}
```

**SSL/TLS Certificate**
```bash
# Let's Encrypt with Certbot
certbot certonly --standalone -d your-domain.com

# Add to production deployment
```

### Performance

**Load Balancing**
```nginx
upstream honeypot_backend {
    least_conn;
    server 10.0.1.10:5000 weight=3;
    server 10.0.1.11:5000 weight=3;
    server 10.0.1.12:5000 weight=2;
}

server {
    listen 443 ssl http2;
    server_name your-domain.com;
    
    location /api/ {
        proxy_pass http://honeypot_backend;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

**Caching**
```bash
# Redis caching for conversation history
# Implement in app/api.py using Flask-Caching
```

**Database Migration** (from in-memory to persistent)
```python
# Replace ConversationManager with database backend
# Recommended: PostgreSQL, MongoDB, or DynamoDB
```

---

## 6. Monitoring & Logging

### Application Logs

```bash
# View logs
tail -f honeypot.log

# Structured logging (JSON format)
# Already configured in utils/monitoring.py
```

### Monitoring Stack

**Prometheus Metrics**
```python
# Add to app/api.py
from prometheus_client import Counter, Histogram
import time

request_count = Counter('api_requests_total', 'Total API requests')
request_duration = Histogram('api_request_duration_seconds', 'Request duration')

@app.before_request
def start_timer():
    g.start_time = time.time()

@app.after_request
def record_metrics(response):
    request_count.labels(method=request.method, endpoint=request.path).inc()
    duration = time.time() - g.start_time
    request_duration.labels(endpoint=request.path).observe(duration)
    return response
```

**Grafana Dashboards**
```yaml
# Import Grafana dashboards for:
# - API Response Times
# - Scam Detection Rate
# - Agent Engagement Rate
# - Error Rates
# - System Resource Usage
```

**ELK Stack (Elasticsearch, Logstash, Kibana)**
```bash
# Ship logs to ELK for centralized logging
# Configure logstash.conf to parse honeypot.log
```

### Health Monitoring

```bash
# Health check endpoint
curl http://localhost:5000/health

# Kubernetes health checks (already configured)
livenessProbe:
  httpGet:
    path: /health
    port: 5000
  initialDelaySeconds: 10
  periodSeconds: 30
```

### Alerting

```yaml
# Prometheus alerts (prometheus.yml)
groups:
  - name: honeypot_alerts
    rules:
      - alert: HighErrorRate
        expr: rate(api_errors_total[5m]) > 0.05
        annotations:
          summary: "High error rate detected"
```

---

## Deployment Checklist

### Pre-deployment
- [ ] All tests passing
- [ ] Environment variables configured
- [ ] Database migrations completed (if applicable)
- [ ] SSL certificates ready
- [ ] Secrets stored securely
- [ ] API keys rotated
- [ ] Load balancer configured
- [ ] Monitoring tools set up

### Deployment
- [ ] Health check passing
- [ ] Database connectivity verified
- [ ] API endpoints responding
- [ ] Rate limiting working
- [ ] Logging functioning

### Post-deployment
- [ ] Monitor error rates
- [ ] Check response times
- [ ] Verify data integrity
- [ ] Test critical workflows
- [ ] Review logs for anomalies
- [ ] Confirm backup status
- [ ] Validate security configuration

---

## Scaling Recommendations

### Small Scale (0-100 conversations/hour)
- Single server deployment
- In-memory conversation storage
- Basic monitoring

### Medium Scale (100-1000 conversations/hour)
- Docker Compose with load balancer
- PostgreSQL for persistent storage
- Redis caching layer
- ELK stack for logging

### Large Scale (1000+ conversations/hour)
- Kubernetes cluster (3+ nodes)
- Database replication/clustering
- Message queue (RabbitMQ/Kafka)
- Distributed caching (Redis cluster)
- Prometheus + Grafana monitoring
- CDN for static content

---

## Rollback Plan

```bash
# Kubernetes rollback
kubectl rollout history deployment/honeypot-api -n honeypot
kubectl rollout undo deployment/honeypot-api -n honeypot

# Docker rollback
docker run -p 5000:5000 honeypot-api:previous-version

# Blue-Green deployment
# Keep both v1 and v2 running, switch via load balancer
```

---

## Disaster Recovery

- **Backup Strategy**: Daily database backups to S3/GCS
- **Restore Procedure**: Test monthly
- **RTO**: 1 hour
- **RPO**: 1 day
- **Redundancy**: Multi-region deployment

```bash
# Backup example
pg_dump honeypot_db | gzip | aws s3 cp - s3://backups/honeypot-$(date +%Y%m%d).sql.gz
```

---

## Maintenance Windows

- Weekly: Log rotation, backup verification
- Monthly: Security updates, dependency updates
- Quarterly: Full system review, capacity planning
- Annually: Disaster recovery drill

---

## Support & Documentation

- Documentation: /README.md
- API Reference: /API_REFERENCE.md
- Quick Start: /QUICKSTART.md
- Issues: Check logs in honeypot.log
- Team: See project documentation

---

Version 1.0.0 - February 2026
"""

if __name__ == '__main__':
    print(DEPLOYMENT_GUIDE)
