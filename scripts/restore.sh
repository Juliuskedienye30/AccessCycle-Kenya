#!/bin/sh
# Restore a backup into the running database. WARNING: replaces all current data.   Usage: sh scripts/restore.sh backups/inua-2027-01-01-0200.sql.gz
set -e
[ -f "$1" ] || { echo "Give the path of a backup file"; exit 1; }
printf "This REPLACES all data in the database. Type YES to continue: "; read ANSWER; [ "$ANSWER" = "YES" ] || exit 1
docker compose stop backend
docker compose exec -T db psql -U inua -d postgres -c "DROP DATABASE IF EXISTS inua;" -c "CREATE DATABASE inua OWNER inua;"
gunzip -c "$1" | docker compose exec -T db psql -U inua -d inua
docker compose start backend
echo "Restore finished."
