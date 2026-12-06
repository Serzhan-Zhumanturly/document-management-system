#!/bin/bash
set -euo pipefail

cd "$(dirname "$0")/.."

mkdir -p backups
chmod 700 backups

TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
BACKUP_FILE="backups/documents_${TIMESTAMP}.sql"
TEMP_FILE="${BACKUP_FILE}.tmp"

trap 'rm -f "$TEMP_FILE"' EXIT

echo "Creating PostgreSQL backup..."

docker compose exec -T db sh -c \
    'exec pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB"' \
    > "$TEMP_FILE"

chmod 600 "$TEMP_FILE"
mv "$TEMP_FILE" "$BACKUP_FILE"

echo "Backup created: $BACKUP_FILE"
