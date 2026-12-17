#!/bin/sh
# Daily database backup. Run from the project folder; schedule with cron, e.g.:  0 2 * * * cd /opt/inua && sh scripts/backup.sh
# Copy the files in ./backups to a DIFFERENT machine or storage account too, and practise a restore (see DEPLOYMENT.md).
set -e
mkdir -p backups
FILE="backups/inua-$(date +%Y-%m-%d-%H%M).sql.gz"
docker compose exec -T db pg_dump -U inua inua | gzip > "$FILE"
echo "Backup written: $FILE ($(du -h "$FILE" | cut -f1))"
find backups -name 'inua-*.sql.gz' -mtime +14 -delete
