# Makefile for BlackNode developer experience

.PHONY: help dev test e2e consumer postman stop clean

help:
	@echo "Available targets:"
	@echo "  dev      Start backend in dev mode (hot reload) via docker-compose.override.yml"
	@echo "  test     Run all backend unit/integration tests"
	@echo "  e2e      Run end-to-end tests (requires Docker)"
	@echo "  consumer Start the RabbitMQ consumer (local)"
	@echo "  postman  Run Postman collection via newman (requires newman)"
	@echo "  stop     Stop all running containers"
	@echo "  clean    Remove all containers and volumes (DANGEROUS)"

# Start backend in dev mode (hot reload)
dev:
	docker compose up -d

# Run all backend tests
test:
	pytest -q backend/tests

# Run end-to-end tests (requires Docker)
e2e:
	pytest -m e2e backend/tests

# Start the RabbitMQ consumer (local)
consumer:
	python3 backend/rabbitmq_consumer.py

# Run Postman collection via newman
postman:
	./scripts/run_postman.sh

# Stop all running containers
stop:
	docker compose down

# Remove all containers and volumes (DANGEROUS)
clean:
	docker compose down -v
