#!/usr/bin/env bash
# Run from the project root; copy backups off-server and periodically test a restore.
set -euo pipefail

mkdir -p backups
file="backups/inua-$(date +%Y-%m-%d-%H%M%S).sql.gz"
temporary="${file}.tmp"
trap 'rm -f -- "$temporary"' EXIT

docker compose exec -T db pg_dump -U inua -d inua | gzip -n > "$temporary"
mv -- "$temporary" "$file"
find backups -type f -name 'inua-*.sql.gz' -mtime +14 -delete
printf 'Backup written: %s (%s)\n' "$file" "$(du -h "$file" | cut -f1)"
