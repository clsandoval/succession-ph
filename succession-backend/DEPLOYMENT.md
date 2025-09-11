# Deployment Guide: Succession Tool Flask App

## 🐳 Docker Deployment

This guide covers deploying the Succession Tool Flask application using Docker.

## 📋 Prerequisites

- Docker Engine 20.10+
- Docker Compose 2.0+ (optional, for easier management)

## 🚀 Quick Start

### Option 1: Docker Compose (Recommended)

```bash
# Build and run in production mode
docker-compose up --build

# Run in background
docker-compose up -d --build

# View logs
docker-compose logs -f succession-tool

# Stop the application
docker-compose down
```

### Option 2: Docker Commands

```bash
# Build the image
docker build -t succession-tool .

# Run the container
docker run -d \
  --name succession-tool \
  -p 5000:5000 \
  -e FLASK_ENV=production \
  succession-tool

# View logs
docker logs -f succession-tool

# Stop the container
docker stop succession-tool
docker rm succession-tool
```

## 🔧 Configuration

### Environment Variables

The application supports the following environment variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `FLASK_ENV` | `production` | Flask environment mode |
| `PORT` | `5000` | Port the application listens on |

### Using Environment File

Create a `.env` file in the project root:

```bash
# .env
FLASK_ENV=production
PORT=5000
# Add other environment variables as needed
```

The Docker Compose setup will automatically mount this file.

## 📊 Health Monitoring

The application includes a built-in health check endpoint:

- **Endpoint**: `GET /health`
- **Response**: `{"status": "healthy", "timestamp": "...", "service": "succession-tool-backend"}`

### Docker Health Checks

The Dockerfile includes health check configuration:
- Check interval: 30 seconds
- Timeout: 30 seconds  
- Start period: 5 seconds
- Retries: 3

Check container health:
```bash
docker ps  # Shows health status
docker inspect succession-tool | grep -A 10 "Health"
```

## 🔄 Development Mode

For development with live code reloading:

```bash
# Run development service
docker-compose --profile dev up succession-tool-dev

# This mounts your local code and uses Flask's development server
```

## 📡 Available Endpoints

Once deployed, the following endpoints are available:

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Health check |
| `POST` | `/process` | Process estate planning data |
| `POST` | `/validate-will` | Comprehensive will validation |
| `POST` | `/process-intestate` | Intestate succession calculation |

## 🏗️ Production Deployment

### Cloud Platforms

#### Google Cloud Run
```bash
# Build for Cloud Run
docker build -t gcr.io/PROJECT_ID/succession-tool .

# Push to Container Registry
docker push gcr.io/PROJECT_ID/succession-tool

# Deploy to Cloud Run
gcloud run deploy succession-tool \
  --image gcr.io/PROJECT_ID/succession-tool \
  --port 5000 \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

#### AWS ECS/Fargate
```bash
# Build and tag for ECR
docker build -t succession-tool .
docker tag succession-tool:latest AWS_ACCOUNT.dkr.ecr.REGION.amazonaws.com/succession-tool:latest

# Push to ECR
aws ecr get-login-password --region REGION | docker login --username AWS --password-stdin AWS_ACCOUNT.dkr.ecr.REGION.amazonaws.com
docker push AWS_ACCOUNT.dkr.ecr.REGION.amazonaws.com/succession-tool:latest
```

#### Azure Container Instances
```bash
# Build and push to Azure Container Registry
az acr build --registry REGISTRY_NAME --image succession-tool .

# Deploy to Container Instances
az container create \
  --resource-group RESOURCE_GROUP \
  --name succession-tool \
  --image REGISTRY_NAME.azurecr.io/succession-tool:latest \
  --ports 5000 \
  --environment-variables FLASK_ENV=production
```

#### DigitalOcean App Platform
```yaml
# app.yaml
name: succession-tool
services:
- name: web
  source_dir: /
  github:
    repo: YOUR_USERNAME/succession-tool
    branch: main
  run_command: gunicorn --bind 0.0.0.0:$PORT --workers 4 main:app
  environment_slug: python
  instance_count: 1
  instance_size_slug: basic-xxs
  http_port: 5000
  env:
  - key: FLASK_ENV
    value: production
```

### Kubernetes Deployment

```yaml
# k8s-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: succession-tool
spec:
  replicas: 3
  selector:
    matchLabels:
      app: succession-tool
  template:
    metadata:
      labels:
        app: succession-tool
    spec:
      containers:
      - name: succession-tool
        image: succession-tool:latest
        ports:
        - containerPort: 5000
        env:
        - name: FLASK_ENV
          value: "production"
        - name: PORT
          value: "5000"
        livenessProbe:
          httpGet:
            path: /health
            port: 5000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 5000
          initialDelaySeconds: 5
          periodSeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: succession-tool-service
spec:
  selector:
    app: succession-tool
  ports:
  - protocol: TCP
    port: 80
    targetPort: 5000
  type: LoadBalancer
```

## 🔒 Security Considerations

The Docker image includes several security best practices:

1. **Non-root user**: Application runs as `appuser`
2. **Minimal base image**: Uses `python:3.11-slim`
3. **Dependency scanning**: Regularly update base image and dependencies
4. **No sensitive data**: Environment variables for configuration

### Additional Security Steps

1. **Use secrets management** for sensitive environment variables
2. **Enable HTTPS** in production with reverse proxy (nginx, traefik)
3. **Implement rate limiting** and authentication as needed
4. **Regular security updates** of base image and dependencies

## 📝 Logging

Application logs are written to stdout/stderr and can be accessed via:

```bash
# Docker Compose
docker-compose logs -f succession-tool

# Docker
docker logs -f succession-tool

# Kubernetes
kubectl logs -f deployment/succession-tool
```

## 🔍 Troubleshooting

### Common Issues

1. **Port Already in Use**
   ```bash
   # Check what's using port 5000
   lsof -i :5000
   
   # Use different port
   docker run -p 8000:5000 succession-tool
   ```

2. **Health Check Failing**
   ```bash
   # Check container logs
   docker logs succession-tool
   
   # Test health endpoint manually
   curl http://localhost:5000/health
   ```

3. **Build Failures**
   ```bash
   # Clean Docker cache
   docker system prune -a
   
   # Rebuild without cache
   docker build --no-cache -t succession-tool .
   ```

4. **Memory Issues**
   ```bash
   # Increase Docker memory limit
   # Or reduce Gunicorn workers in Dockerfile
   CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--timeout", "120", "main:app"]
   ```

## 📈 Performance Optimization

### Gunicorn Configuration

Adjust workers based on your environment:

```bash
# Formula: (2 x CPU cores) + 1
# For 2 CPU cores: 5 workers
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "5", "--timeout", "120", "main:app"]

# For high memory usage, reduce workers
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--max-requests", "1000", "main:app"]
```

### Multi-stage Build (Optional)

For smaller production images:

```dockerfile
# Build stage
FROM python:3.11-slim as builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --user -r requirements.txt

# Production stage  
FROM python:3.11-slim
WORKDIR /app
COPY --from=builder /root/.local /root/.local
COPY . .
ENV PATH=/root/.local/bin:$PATH
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "main:app"]
```

This deployment guide provides comprehensive instructions for deploying the Succession Tool Flask application in various environments! 🚀 