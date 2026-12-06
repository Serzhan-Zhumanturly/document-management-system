#!/bin/bash
set -euo pipefail

cd "$(dirname "$0")/.."

echo "=== Container Status ==="
docker compose ps

echo ""
echo "=== API Health Check ==="

if curl --fail --silent --show-error \
    http://localhost:8000/health; then
    echo ""
    echo "API is healthy"
else
    echo ""
    echo "API health check failed"
    exit 1
fi

echo ""
echo "=== Resource Usage ==="
docker stats --no-stream \
    $(docker compose ps -q)
