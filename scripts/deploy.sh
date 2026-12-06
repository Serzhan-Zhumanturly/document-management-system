#!/bin/bash
set -euo pipefail

cd "$(dirname "$0")/.."

echo "=== Deploy started ==="

if [ ! -f .env ]; then
    echo "ERROR: .env file not found"
    exit 1
fi

docker compose config --quiet

echo "Building and starting containers..."
docker compose up -d --build --wait

echo "=== Deployment completed ==="
docker compose ps
