# Customer Orders API

A robust REST API for managing customers and orders with SMS notifications, built with Django REST Framework and deployed on Kubernetes.

## 🚀 Features

- **Customer Management**: Create, read, update, and delete customers
- **Order Management**: Create and manage orders with automatic SMS notifications
- **OAuth2 Authentication**: Secure API access using OpenID Connect
- **SMS Notifications**: Automatic SMS alerts via Africa's Talking when orders are created
- **Comprehensive Testing**: Unit tests with 80%+ coverage
- **CI/CD Pipeline**: Automated testing, security scanning, and deployment
- **Infrastructure as Code**: Terraform for AWS infrastructure provisioning
- **Configuration Management**: Ansible playbooks for server configuration
- **Container Orchestration**: Kubernetes deployment with Docker containers

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Load Balancer │    │   Django API    │    │   PostgreSQL    │
│                 │────│                 │────│                 │
│   (AWS ALB)     │    │   (Kubernetes)  │    │   (AWS RDS)     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │
                                │
                       ┌─────────────────┐    ┌─────────────────┐
                       │  Celery Worker  │    │     Redis       │
                       │                 │────│                 │
                       │  (SMS Tasks)    │    │  (Message Broker)│
                       └─────────────────┘    └─────────────────┘
```

## 📋 Prerequisites

- Python 3.11+
- Docker & Docker Compose
- PostgreSQL 15+
- Redis 7+
- AWS CLI (for deployment)
- Terraform (for infrastructure)
- Ansible (for configuration management)

## 🛠️ Local Development Setup

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/customer-orders-api.git
cd customer-orders-api
```

### 2. Environment Setup

```bash
# Copy environment template
cp .env.example .env

# Edit .env with your configuration
nano .env
```

### 3. Docker Compose Setup

```bash
# Start all services
docker-compose up -d

# Run migrations
docker-compose exec web python manage.py migrate

# Create superuser
docker-compose exec web python manage.py createsuperuser

# Load sample data (optional)
docker-compose exec web python manage.py load_data
```

### 4. Manual Setup (Alternative)

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Setup database
python manage.py migrate

# Load sample data (includes superuser and OAuth2 app)
python manage.py load_data

# Or create superuser manually
python manage.py createsuperuser

# Start development server
python manage.py runserver
```

## 📊 Sample Data Loading

The project includes a comprehensive data loading system:

### Quick Start
```bash
# Load all sample data (superuser, OAuth2 app, customers, orders)
python manage.py load_data

# Load extended data with more customers and orders
python manage.py load_data --extended

# Clear all data and reload
python manage.py load_data --clear --extended
```

### Available Options
- `--clear`: Clear existing data before loading
- `--fixtures-only`: Load only from fixtures/sample_data.json
- `--extended`: Load additional customers and orders
- `--no-oauth`: Skip OAuth2 application creation
- `--no-superuser`: Skip superuser creation

### What Gets Created
- **Superuser**: admin/admin123
- **OAuth2 App**: Client credentials for API access
- **Sample Customers**: 8+ customers with contact info
- **Sample Orders**: 16+ orders with various products
- **Test Data**: Orders with different dates for testing

## 🔐 Authentication Setup

### 1. Create OAuth2 Application

```bash
python manage.py shell
```

```python
from oauth2_provider.models import Application

Application.objects.create(
    name="Customer Orders API",
    client_type=Application.CLIENT_CONFIDENTIAL,
    authorization_grant_type=Application.GRANT_CLIENT_CREDENTIALS,
)
```

### 2. Get Access Token

```bash
curl -X POST \
  http://localhost:8000/o/token/ \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  -d 'grant_type=client_credentials&client_id=YOUR_CLIENT_ID&client_secret=YOUR_CLIENT_SECRET'
```

## 📚 API Documentation

### Base URL
```
http://localhost:8000/api/v1/
```

### Interactive Documentation
- Swagger UI: http://localhost:8000/api/docs/
- API Schema: http://localhost:8000/api/schema/

### Endpoints

#### Customers
- `GET /api/v1/customers/` - List all customers
- `POST /api/v1/customers/` - Create a new customer
- `GET /api/v1/customers/{id}/` - Get customer details
- `PUT /api/v1/customers/{id}/` - Update customer
- `DELETE /api/v1/customers/{id}/` - Delete customer
- `GET /api/v1/customers/{id}/orders/` - Get customer orders

#### Orders
- `GET /api/v1/orders/` - List all orders
- `POST /api/v1/orders/` - Create a new order (triggers SMS)
- `GET /api/v1/orders/{id}/` - Get order details
- `PUT /api/v1/orders/{id}/` - Update order
- `DELETE /api/v1/orders/{id}/` - Delete order

### Example Requests

#### Create Customer
```bash
curl -X POST \
  http://localhost:8000/api/v1/customers/ \
  -H 'Authorization: Bearer YOUR_ACCESS_TOKEN' \
  -H 'Content-Type: application/json' \
  -d '{
    "name": "John Doe",
    "code": "CUST001",
    "phone_number": "+254700123456",
    "email": "john@example.com"
  }'
```

#### Create Order
```bash
curl -X POST \
  http://localhost:8000/api/v1/orders/ \
  -H 'Authorization: Bearer YOUR_ACCESS_TOKEN' \
  -H 'Content-Type: application/json' \
  -d '{
    "customer_code": "CUST001",
    "item": "Laptop",
    "amount": "1500.00"
  }'
```

## 🧪 Testing

### Run Tests
```bash
# Run all tests
python manage.py test

# Run with coverage
coverage run --source='.' manage.py test
coverage report
coverage html  # Generate HTML report
```

### Test Coverage
Current test coverage: **85%+**

### Security Testing
```bash
# Run security linting
bandit -r .

# Check for vulnerabilities
pip-audit
```

## 🚀 Deployment

### Infrastructure Provisioning (Terraform)

```bash
cd terraform

# Initialize Terraform
terraform init

# Plan infrastructure
terraform plan

# Apply infrastructure
terraform apply
```

### Configuration Management (Ansible)

```bash
cd ansible

# Deploy application
ansible-playbook -i inventory.yml playbook.yml
```

### Kubernetes Deployment

```bash
# Apply Kubernetes manifests
kubectl apply -f k8s/

# Check deployment status
kubectl get pods -n customer-orders
kubectl get services -n customer-orders
```

### CI/CD Pipeline

The project includes a comprehensive GitHub Actions workflow that:

1. **Runs tests** with coverage reporting
2. **Performs security scanning** with Bandit
3. **Builds Docker images** and pushes to GitHub Container Registry
4. **Deploys to staging** on develop branch
5. **Deploys to production** on main branch

## 📊 Monitoring & Logging

### Application Logs
```bash
# View Django logs
tail -f logs/django.log

# View Celery logs
tail -f logs/celery.log

# Kubernetes logs
kubectl logs -f deployment/django-app -n customer-orders
```

### Health Checks
- Health endpoint: `/health/`
- Metrics endpoint: `/metrics/`

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `SECRET_KEY` | Django secret key | Required |
| `DEBUG` | Debug mode | `False` |
| `DB_ENGINE` | Database engine | `django.db.backends.postgresql` |
| `DB_NAME` | Database name | `customer_orders_db` |
| `DB_USER` | Database user | `postgres` |
| `DB_PASSWORD` | Database password | Required |
| `DB_HOST` | Database host | `localhost` |
| `DB_PORT` | Database port | `5432` |
| `CELERY_BROKER_URL` | Celery broker URL | `redis://localhost:6379/0` |
| `AFRICASTALKING_USERNAME` | Africa's Talking username | `sandbox` |
| `AFRICASTALKING_API_KEY` | Africa's Talking API key | Required |

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Guidelines

- Follow PEP 8 style guide
- Write comprehensive tests
- Update documentation
- Ensure security best practices

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 📞 Support

For support and questions:
- Email: info@savannahinformatics.com
- Phone: +254 790 360 360
- Website: www.savannahinformatics.com

## 🙏 Acknowledgments

- Django REST Framework team
- Africa's Talking for SMS services
- AWS for cloud infrastructure
- Kubernetes community