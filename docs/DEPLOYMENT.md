# Deployment Guide

This guide covers the complete deployment process for the Customer Orders API, from infrastructure provisioning to application deployment.

## Prerequisites

### Required Tools
- AWS CLI v2.x
- Terraform v1.0+
- kubectl v1.28+
- Ansible v2.9+
- Docker v20.x+
- Helm v3.x (optional)

### AWS Account Setup
1. Create AWS account with appropriate permissions
2. Configure AWS CLI with credentials
3. Ensure sufficient service limits for EKS, RDS, etc.

## Infrastructure Deployment

### 1. Terraform Infrastructure Provisioning

#### Initialize Terraform
```bash
cd terraform
terraform init
```

#### Configure Variables
Create `terraform.tfvars`:
```hcl
aws_region = "us-west-2"
project_name = "customer-orders"
environment = "production"

# VPC Configuration
vpc_cidr = "10.0.0.0/16"
availability_zones = ["us-west-2a", "us-west-2b"]
public_subnet_cidrs = ["10.0.1.0/24", "10.0.2.0/24"]
private_subnet_cidrs = ["10.0.10.0/24", "10.0.20.0/24"]

# EKS Configuration
kubernetes_version = "1.28"
node_instance_types = ["t3.medium"]
node_desired_size = 2
node_max_size = 4
node_min_size = 1

# RDS Configuration
db_instance_class = "db.t3.micro"
db_allocated_storage = 20
db_max_allocated_storage = 100
db_name = "customer_orders_db"
db_username = "postgres"
db_password = "your-secure-password"
```

#### Deploy Infrastructure
```bash
# Plan deployment
terraform plan -var-file="terraform.tfvars"

# Apply infrastructure
terraform apply -var-file="terraform.tfvars"

# Save outputs
terraform output > ../outputs.txt
```

### 2. Configure kubectl for EKS

```bash
# Update kubeconfig
aws eks update-kubeconfig --region us-west-2 --name customer-orders-cluster

# Verify connection
kubectl get nodes
```

## Application Deployment

### 1. Container Image Build and Push

#### Build Docker Image
```bash
# Build image
docker build -t customer-orders:latest .

# Tag for registry
docker tag customer-orders:latest ghcr.io/your-username/customer-orders:latest

# Push to registry
docker push ghcr.io/your-username/customer-orders:latest
```

### 2. Kubernetes Deployment

#### Create Namespace and Secrets
```bash
# Apply namespace
kubectl apply -f k8s/namespace.yaml

# Create secrets (update base64 values first)
kubectl apply -f k8s/secrets.yaml

# Apply configmap
kubectl apply -f k8s/configmap.yaml
```

#### Deploy Database and Redis
```bash
# Deploy PostgreSQL
kubectl apply -f k8s/postgres.yaml

# Deploy Redis
kubectl apply -f k8s/redis.yaml

# Wait for services to be ready
kubectl wait --for=condition=ready pod -l app=postgres -n customer-orders --timeout=300s
kubectl wait --for=condition=ready pod -l app=redis -n customer-orders --timeout=300s
```

#### Deploy Application
```bash
# Update image in django-app.yaml
sed -i 's|customer-orders:latest|ghcr.io/your-username/customer-orders:latest|g' k8s/django-app.yaml

# Deploy application
kubectl apply -f k8s/django-app.yaml

# Wait for deployment
kubectl wait --for=condition=available deployment/django-app -n customer-orders --timeout=300s
```

#### Run Database Migrations
```bash
# Get pod name
POD_NAME=$(kubectl get pods -n customer-orders -l app=django-app -o jsonpath='{.items[0].metadata.name}')

# Run migrations
kubectl exec -n customer-orders $POD_NAME -- python manage.py migrate

# Create superuser (interactive)
kubectl exec -it -n customer-orders $POD_NAME -- python manage.py createsuperuser
```

### 3. Verify Deployment

```bash
# Check all pods
kubectl get pods -n customer-orders

# Check services
kubectl get services -n customer-orders

# Check ingress (if configured)
kubectl get ingress -n customer-orders

# View logs
kubectl logs -f deployment/django-app -n customer-orders
```

## Configuration Management with Ansible

### 1. Prepare Inventory

Update `ansible/inventory.yml` with your server IPs:
```yaml
all:
  children:
    web_servers:
      hosts:
        web1:
          ansible_host: 10.0.1.10
        web2:
          ansible_host: 10.0.1.11
      vars:
        ansible_user: ubuntu
        ansible_ssh_private_key_file: ~/.ssh/your-key.pem
```

### 2. Configure Variables

Create `ansible/group_vars/all.yml`:
```yaml
# Application Configuration
django_secret_key: "your-secret-key"
allowed_hosts: "your-domain.com,localhost"

# Database Configuration
db_name: customer_orders_db
db_user: postgres
db_password: your-db-password
db_host: your-rds-endpoint
db_port: 5432

# Celery Configuration
celery_broker_url: "redis://your-redis-endpoint:6379/0"
celery_result_backend: "redis://your-redis-endpoint:6379/0"

# SMS Configuration
africastalking_username: "your-username"
africastalking_api_key: "your-api-key"

# Server Configuration
server_name: "your-domain.com"
```

### 3. Run Ansible Playbook

```bash
cd ansible

# Test connectivity
ansible all -i inventory.yml -m ping

# Run playbook
ansible-playbook -i inventory.yml playbook.yml

# Run with specific tags
ansible-playbook -i inventory.yml playbook.yml --tags "deploy"
```

## SSL/TLS Configuration

### 1. Using cert-manager (Recommended for Kubernetes)

```bash
# Install cert-manager
kubectl apply -f https://github.com/cert-manager/cert-manager/releases/download/v1.13.0/cert-manager.yaml

# Create ClusterIssuer
cat <<EOF | kubectl apply -f -
apiVersion: cert-manager.io/v1
kind: ClusterIssuer
metadata:
  name: letsencrypt-prod
spec:
  acme:
    server: https://acme-v02.api.letsencrypt.org/directory
    email: your-email@example.com
    privateKeySecretRef:
      name: letsencrypt-prod
    solvers:
    - http01:
        ingress:
          class: nginx
EOF
```

### 2. Configure Ingress with TLS

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: customer-orders-ingress
  namespace: customer-orders
  annotations:
    cert-manager.io/cluster-issuer: "letsencrypt-prod"
    nginx.ingress.kubernetes.io/ssl-redirect: "true"
spec:
  tls:
  - hosts:
    - api.your-domain.com
    secretName: customer-orders-tls
  rules:
  - host: api.your-domain.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: django-service
            port:
              number: 80
```

## Monitoring Setup

### 1. Prometheus and Grafana

```bash
# Add Helm repositories
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo add grafana https://grafana.github.io/helm-charts
helm repo update

# Install Prometheus
helm install prometheus prometheus-community/kube-prometheus-stack \
  --namespace monitoring \
  --create-namespace

# Install Grafana
helm install grafana grafana/grafana \
  --namespace monitoring \
  --set adminPassword=admin123
```

### 2. Application Metrics

Add to Django settings:
```python
# Prometheus metrics
INSTALLED_APPS += ['django_prometheus']
MIDDLEWARE = ['django_prometheus.middleware.PrometheusBeforeMiddleware'] + MIDDLEWARE
MIDDLEWARE += ['django_prometheus.middleware.PrometheusAfterMiddleware']
```

## Backup and Recovery

### 1. Database Backup

```bash
# Create backup script
cat <<EOF > backup-db.sh
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="customer_orders_backup_\$DATE.sql"

kubectl exec -n customer-orders deployment/postgres -- \
  pg_dump -U postgres customer_orders_db > \$BACKUP_FILE

# Upload to S3
aws s3 cp \$BACKUP_FILE s3://your-backup-bucket/database/

# Clean up local file
rm \$BACKUP_FILE
EOF

chmod +x backup-db.sh
```

### 2. Automated Backup with CronJob

```yaml
apiVersion: batch/v1
kind: CronJob
metadata:
  name: database-backup
  namespace: customer-orders
spec:
  schedule: "0 2 * * *"  # Daily at 2 AM
  jobTemplate:
    spec:
      template:
        spec:
          containers:
          - name: backup
            image: postgres:15
            command:
            - /bin/bash
            - -c
            - |
              pg_dump -h postgres-service -U postgres customer_orders_db > /backup/backup_$(date +%Y%m%d_%H%M%S).sql
              aws s3 cp /backup/ s3://your-backup-bucket/database/ --recursive
            env:
            - name: PGPASSWORD
              valueFrom:
                secretKeyRef:
                  name: customer-orders-secrets
                  key: DB_PASSWORD
            volumeMounts:
            - name: backup-storage
              mountPath: /backup
          volumes:
          - name: backup-storage
            emptyDir: {}
          restartPolicy: OnFailure
```

## Scaling Configuration

### 1. Horizontal Pod Autoscaler

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: django-app-hpa
  namespace: customer-orders
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: django-app
  minReplicas: 3
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
```

### 2. Cluster Autoscaler

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: cluster-autoscaler
  namespace: kube-system
spec:
  template:
    spec:
      containers:
      - image: k8s.gcr.io/autoscaling/cluster-autoscaler:v1.28.0
        name: cluster-autoscaler
        command:
        - ./cluster-autoscaler
        - --v=4
        - --stderrthreshold=info
        - --cloud-provider=aws
        - --skip-nodes-with-local-storage=false
        - --expander=least-waste
        - --node-group-auto-discovery=asg:tag=k8s.io/cluster-autoscaler/enabled,k8s.io/cluster-autoscaler/customer-orders-cluster
```

## Troubleshooting

### Common Issues

#### 1. Pod Startup Issues
```bash
# Check pod status
kubectl describe pod <pod-name> -n customer-orders

# Check logs
kubectl logs <pod-name> -n customer-orders

# Check events
kubectl get events -n customer-orders --sort-by='.lastTimestamp'
```

#### 2. Database Connection Issues
```bash
# Test database connectivity
kubectl run -it --rm debug --image=postgres:15 --restart=Never -- \
  psql -h postgres-service.customer-orders.svc.cluster.local -U postgres -d customer_orders_db
```

#### 3. Service Discovery Issues
```bash
# Check service endpoints
kubectl get endpoints -n customer-orders

# Test service connectivity
kubectl run -it --rm debug --image=busybox --restart=Never -- \
  nslookup django-service.customer-orders.svc.cluster.local
```

### Performance Tuning

#### 1. Database Performance
```sql
-- Check slow queries
SELECT query, mean_time, calls 
FROM pg_stat_statements 
ORDER BY mean_time DESC 
LIMIT 10;

-- Check index usage
SELECT schemaname, tablename, attname, n_distinct, correlation 
FROM pg_stats 
WHERE schemaname = 'public';
```

#### 2. Application Performance
```bash
# Check resource usage
kubectl top pods -n customer-orders

# Check node resource usage
kubectl top nodes
```

## Security Hardening

### 1. Network Policies

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: customer-orders-netpol
  namespace: customer-orders
spec:
  podSelector: {}
  policyTypes:
  - Ingress
  - Egress
  ingress:
  - from:
    - namespaceSelector:
        matchLabels:
          name: ingress-nginx
  egress:
  - to:
    - namespaceSelector:
        matchLabels:
          name: kube-system
  - to: []
    ports:
    - protocol: TCP
      port: 5432  # PostgreSQL
    - protocol: TCP
      port: 6379  # Redis
```

### 2. Pod Security Standards

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: customer-orders
  labels:
    pod-security.kubernetes.io/enforce: restricted
    pod-security.kubernetes.io/audit: restricted
    pod-security.kubernetes.io/warn: restricted
```

## Maintenance Procedures

### 1. Rolling Updates

```bash
# Update image
kubectl set image deployment/django-app django-app=ghcr.io/your-username/customer-orders:v2.0.0 -n customer-orders

# Check rollout status
kubectl rollout status deployment/django-app -n customer-orders

# Rollback if needed
kubectl rollout undo deployment/django-app -n customer-orders
```

### 2. Database Maintenance

```bash
# Run migrations
kubectl exec -n customer-orders deployment/django-app -- python manage.py migrate

# Collect static files
kubectl exec -n customer-orders deployment/django-app -- python manage.py collectstatic --noinput
```

This deployment guide provides a comprehensive approach to deploying the Customer Orders API in a production environment with proper security, monitoring, and maintenance procedures.