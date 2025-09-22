.PHONY: help install test lint format migrate run docker-build docker-up docker-down clean

help:  ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Targets:'
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  %-15s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

install:  ## Install dependencies
	pip install -r requirements.txt

test:  ## Run tests
	python manage.py test
	coverage run --source='.' manage.py test
	coverage report

test-coverage:  ## Run tests with coverage report
	coverage run --source='.' manage.py test
	coverage report --fail-under=80
	coverage html

lint:  ## Run linting
	black --check .
	isort --check-only .
	bandit -r . -x tests/

format:  ## Format code
	black .
	isort .

migrate:  ## Run database migrations
	python manage.py makemigrations
	python manage.py migrate

run:  ## Run development server
	python manage.py runserver

celery:  ## Run Celery worker
	celery -A config worker --loglevel=info

create-superuser:  ## Create Django superuser
	python manage.py createsuperuser

create-oauth-app:  ## Create OAuth2 application
	python manage.py create_oauth_app

load-data:  ## Load sample data (recommended)
	python manage.py load_data

load-data-extended:  ## Load extended sample data with more customers and orders
	python manage.py load_data --extended

load-fixtures:  ## Load data from fixtures only
	python manage.py load_data --fixtures-only

clear-data:  ## Clear all sample data
	python manage.py load_data --clear

reload-data:  ## Clear and reload all sample data
	python manage.py load_data --clear --extended

docker-build:  ## Build Docker image
	docker build -t customer-orders:latest .

docker-up:  ## Start Docker Compose services
	docker-compose up -d

docker-down:  ## Stop Docker Compose services
	docker-compose down

docker-logs:  ## View Docker Compose logs
	docker-compose logs -f

docker-shell:  ## Open shell in web container
	docker-compose exec web python manage.py shell

docker-migrate:  ## Run migrations in Docker
	docker-compose exec web python manage.py migrate

docker-test:  ## Run tests in Docker
	docker-compose exec web python manage.py test

k8s-deploy:  ## Deploy to Kubernetes
	kubectl apply -f k8s/

k8s-delete:  ## Delete Kubernetes resources
	kubectl delete -f k8s/

terraform-init:  ## Initialize Terraform
	cd terraform && terraform init

terraform-plan:  ## Plan Terraform deployment
	cd terraform && terraform plan

terraform-apply:  ## Apply Terraform configuration
	cd terraform && terraform apply

terraform-destroy:  ## Destroy Terraform infrastructure
	cd terraform && terraform destroy

ansible-deploy:  ## Deploy with Ansible
	cd ansible && ansible-playbook -i inventory.yml playbook.yml

clean:  ## Clean up temporary files
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	rm -rf .coverage htmlcov/
	rm -rf .pytest_cache/

security-scan:  ## Run security scan
	bandit -r . -f json -o bandit-report.json
	safety check

setup-dev:  ## Setup development environment
	make install
	make migrate
	make load-data

ci:  ## Run CI pipeline locally
	make lint
	make test-coverage
	make security-scan