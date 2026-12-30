SHELL := /usr/bin/env bash

.PHONY: help validate lint test up down clean

help:
	@echo "Available commands:"
	@echo "  make validate  - Validate YAML configs and Compose file"
	@echo "  make lint      - Run Python syntax checks"
	@echo "  make test      - Execute automated test suite"
	@echo "  make up        - Start local OTel + Jaeger + Prometheus stack"
	@echo "  make down      - Stop local stack"
	@echo "  make clean     - Clean temporary Python cache files"

validate:
	python3 -c "import glob, yaml; files = ['docker-compose.yml', 'otel-collector-config.yaml', 'sampling-processor.yaml', 'prometheus.yml', '.github/workflows/ci.yml'] + glob.glob('k8s/*.yaml'); [list(yaml.safe_load_all(open(f))) for f in files]; print(f'Validated {len(files)} YAML files.')"

lint:
	python3 -m py_compile sample-app/app.py tests/test_validation.py

test:
	python3 -m pytest -v

up:
	docker compose up -d

down:
	docker compose down

clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -exec rm -rf {} +
