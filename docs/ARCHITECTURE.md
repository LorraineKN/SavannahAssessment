# System Architecture

## Overview

The Customer Orders API is built using a microservices architecture deployed on Kubernetes, with a focus on scalability, reliability, and maintainability.

## Architecture Diagram

```
                                    ┌─────────────────────────────────────────┐
                                    │                Internet                 │
                                    └─────────────────┬───────────────────────┘
                                                      │
                                    ┌─────────────────▼───────────────────────┐
                                    │            AWS ALB/ELB                  │
                                    │         (Load Balancer)                 │
                                    └─────────────────┬───────────────────────┘
                                                      │
                        ┌─────────────────────────────▼─────────────────────────────┐
                        │                    EKS Cluster                            │
                        │  ┌─────────────────────────────────────────────────────┐  │
                        │  │                 Ingress Controller                  │  │
                        │  └─────────────────┬───────────────────────────────────┘  │
                        │                    │                                      │
                        │  ┌─────────────────▼───────────────────────────────────┐  │
                        │  │              Django API Pods                       │  │
                        │  │           (3 replicas for HA)                      │  │
                        │  │                                                     │  │
                        │  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐ │  │
                        │  │  │   Pod 1     │  │   Pod 2     │  │   Pod 3     │ │  │
                        │  │  │             │  │             │  │             │ │  │
                        │  │  │ Django API  │  │ Django API  │  │ Django API  │ │  │
                        │  │  │ Gunicorn    │  │ Gunicorn    │  │ Gunicorn    │ │  │
                        │  │  └─────────────┘  └─────────────┘  └─────────────┘ │  │
                        │  └─────────────────┬───────────────────────────────────┘  │
                        │                    │                                      │
                        │  ┌─────────────────▼───────────────────────────────────┐  │
                        │  │              Celery Workers                         │  │
                        │  │           (2 replicas for SMS)                     │  │
                        │  │                                                     │  │
                        │  │  ┌─────────────┐  ┌─────────────┐                  │  │
                        │  │  │  Worker 1   │  │  Worker 2   │                  │  │
                        │  │  │             │  │             │                  │  │
                        │  │  │ SMS Tasks   │  │ SMS Tasks   │                  │  │
                        │  │  │ Processing  │  │ Processing  │                  │  │
                        │  │  └─────────────┘  └─────────────┘                  │  │
                        │  └─────────────────────────────────────────────────────┘  │
                        └─────────────────────────────────────────────────────────────┘
                                                      │
                        ┌─────────────────────────────▼─────────────────────────────┐
                        │                    Data Layer                             │
                        │                                                           │
                        │  ┌─────────────────┐              ┌─────────────────┐    │
                        │  │   PostgreSQL    │              │      Redis      │    │
                        │  │   (AWS RDS)     │              │   (ElastiCache) │    │
                        │  │                 │              │                 │    │
                        │  │ - Customers     │              │ - Message Queue │    │
                        │  │ - Orders        │              │ - Session Store │    │
                        │  │ - OAuth Tokens  │              │ - Cache         │    │
                        │  └─────────────────┘              └─────────────────┘    │
                        └─────────────────────────────────────────────────────────────┘
                                                      │
                        ┌─────────────────────────────▼─────────────────────────────┐
                        │                External Services                          │
                        │                                                           │
                        │  ┌─────────────────┐              ┌─────────────────┐    │
                        │  │ Africa's Talking│              │   OAuth Provider│    │
                        │  │   SMS Gateway   │              │   (Optional)    │    │
                        │  │                 │              │                 │    │
                        │  │ - SMS Delivery  │              │ - Authentication│    │
                        │  │ - Notifications │              │ - Authorization │    │
                        │  └─────────────────┘              └─────────────────┘    │
                        └─────────────────────────────────────────────────────────────┘
```

## Components

### 1. API Layer (Django REST Framework)

**Purpose**: Handles HTTP requests, authentication, and business logic

**Components**:
- Django REST Framework for API endpoints
- OAuth2 Provider for authentication
- Custom serializers for data validation
- ViewSets for CRUD operations

**Scaling**: Horizontal scaling with multiple pod replicas

### 2. Task Queue (Celery)

**Purpose**: Asynchronous processing of SMS notifications

**Components**:
- Celery workers for background tasks
- Redis as message broker
- Task retry mechanisms
- Monitoring and logging

**Scaling**: Independent scaling based on queue length

### 3. Data Layer

#### PostgreSQL (AWS RDS)
- **Primary database** for persistent data
- **Multi-AZ deployment** for high availability
- **Automated backups** and point-in-time recovery
- **Read replicas** for read scaling (future)

#### Redis (AWS ElastiCache)
- **Message broker** for Celery tasks
- **Session storage** for OAuth tokens
- **Caching layer** for frequently accessed data

### 4. Infrastructure Layer

#### Kubernetes (AWS EKS)
- **Container orchestration** and management
- **Service discovery** and load balancing
- **Auto-scaling** based on CPU/memory usage
- **Rolling deployments** for zero-downtime updates

#### AWS Services
- **EKS**: Managed Kubernetes service
- **RDS**: Managed PostgreSQL database
- **ElastiCache**: Managed Redis service
- **ALB**: Application Load Balancer
- **ECR**: Container registry
- **VPC**: Network isolation and security

## Data Flow

### 1. Customer Creation Flow
```
Client → ALB → Ingress → Django API → PostgreSQL
```

### 2. Order Creation Flow
```
Client → ALB → Ingress → Django API → PostgreSQL
                                   ↓
                              Celery Task → Redis → Celery Worker → Africa's Talking
```

### 3. Authentication Flow
```
Client → OAuth2 Token Request → Django OAuth2 Provider → PostgreSQL
Client → API Request with Token → Django API → Token Validation → Business Logic
```

## Security Architecture

### 1. Network Security
- **VPC isolation** with private subnets
- **Security groups** for fine-grained access control
- **Network ACLs** for additional layer of security
- **TLS encryption** for all external communication

### 2. Application Security
- **OAuth2/OpenID Connect** for authentication
- **JWT tokens** with expiration
- **Input validation** and sanitization
- **SQL injection protection** via ORM
- **CORS configuration** for cross-origin requests

### 3. Infrastructure Security
- **IAM roles** with least privilege principle
- **Secrets management** via Kubernetes secrets
- **Container image scanning** in CI/CD pipeline
- **Regular security updates** and patches

## Scalability Considerations

### 1. Horizontal Scaling
- **API pods**: Scale based on CPU/memory usage
- **Celery workers**: Scale based on queue length
- **Database**: Read replicas for read scaling

### 2. Vertical Scaling
- **Resource limits** and requests for pods
- **Database instance sizing** based on workload
- **Redis memory allocation** for caching

### 3. Auto-scaling Policies
```yaml
# HPA for Django API
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: django-api-hpa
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
```

## Monitoring and Observability

### 1. Application Metrics
- **Request rate** and response times
- **Error rates** and status codes
- **Database query performance**
- **Celery task metrics**

### 2. Infrastructure Metrics
- **Pod CPU/memory usage**
- **Node resource utilization**
- **Network traffic and latency**
- **Storage usage and IOPS**

### 3. Logging Strategy
- **Centralized logging** with ELK stack
- **Structured logging** with JSON format
- **Log aggregation** from all components
- **Alert rules** for critical errors

## Disaster Recovery

### 1. Backup Strategy
- **Database backups**: Daily automated backups with 7-day retention
- **Configuration backups**: GitOps approach with version control
- **Container images**: Multi-region registry replication

### 2. Recovery Procedures
- **RTO (Recovery Time Objective)**: 4 hours
- **RPO (Recovery Point Objective)**: 1 hour
- **Failover procedures** documented and tested
- **Regular disaster recovery drills**

## Performance Optimization

### 1. Database Optimization
- **Connection pooling** with pgbouncer
- **Query optimization** and indexing
- **Database monitoring** and slow query analysis
- **Read/write splitting** for high-traffic scenarios

### 2. Caching Strategy
- **Redis caching** for frequently accessed data
- **HTTP caching** headers for static content
- **Database query caching** at ORM level
- **CDN integration** for static assets

### 3. API Optimization
- **Pagination** for large result sets
- **Field selection** to reduce payload size
- **Compression** for HTTP responses
- **Rate limiting** to prevent abuse

## Future Enhancements

### 1. Microservices Evolution
- **Service decomposition** as system grows
- **Event-driven architecture** with message queues
- **API gateway** for service mesh
- **Circuit breakers** for resilience

### 2. Advanced Features
- **GraphQL API** for flexible queries
- **Real-time notifications** with WebSockets
- **Machine learning** for order predictions
- **Multi-tenant architecture** for SaaS model