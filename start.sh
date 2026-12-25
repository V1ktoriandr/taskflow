
#!/usr/bin/env bash

set -Eeuo pipefail

PROJECT_NAME="TaskFlow"
COMPOSE_FILE="docker-compose.yaml"
API_URL="http://127.0.0.1:8000"
MAX_ATTEMPTS=30
WAIT_INTERVAL=2

echo "========================================"
echo "       Starting ${PROJECT_NAME}"
echo "========================================"

# 1. Check Docker availability
if ! docker info >/dev/null 2>&1; then
    echo "ERROR: Docker is not running."
    exit 1
fi

echo "[OK] Docker is available."

# 2. Check required project files
for file in "$COMPOSE_FILE" Dockerfile requirements.txt app/main.py; do
    if [[ ! -f "$file" ]]; then
        echo "ERROR: Required file not found: $file"
        exit 1
    fi
done

echo "[OK] Project files found."

# 3. Validate Docker Compose configuration
echo "Validating Docker Compose configuration..."

docker compose -f "$COMPOSE_FILE" config --quiet

echo "[OK] Docker Compose configuration is valid."

# 4. Build and start all services
echo "Building images and starting services..."

docker compose -f "$COMPOSE_FILE" up -d --build

# 5. Wait until API becomes healthy
echo "Waiting for TaskFlow API..."

API_READY=false

for ((attempt=1; attempt<=MAX_ATTEMPTS; attempt++)); do
    if curl --silent --fail "$API_URL/health" >/dev/null 2>&1; then
        API_READY=true
        break
    fi

    echo "Attempt ${attempt}/${MAX_ATTEMPTS}: API is not ready yet..."
    sleep "$WAIT_INTERVAL"
done

# 6. Handle startup failure
if [[ "$API_READY" != true ]]; then
    echo "ERROR: TaskFlow API did not become ready."

    docker compose -f "$COMPOSE_FILE" ps
    docker compose -f "$COMPOSE_FILE" logs --tail=50 api db

    exit 1
fi

# 7. Display deployment results
echo ""
echo "========================================"
echo "     ${PROJECT_NAME} started successfully!"
echo "========================================"

echo ""
echo "Container status:"
docker compose -f "$COMPOSE_FILE" ps

echo ""
echo "API health check:"
curl --silent --fail "$API_URL/health"
echo ""

echo ""
echo "API documentation: ${API_URL}/docs"
echo "========================================"
