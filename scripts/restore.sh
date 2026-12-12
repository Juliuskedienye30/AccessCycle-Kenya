#!/usr/bin/env bash
# Restore replaces all data in the inua database.
set -euo pipefail

if [[ $# -ne 1 || ! -f "$1" ]]; then
  printf 'Usage: %s path/to/inua-backup.sql.gz\n' "$0" >&2
  exit 1
fi
gzip -t -- "$1"
read -r -p "This REPLACES all current database data. Type YES to continue: " answer
if [[ "$answer" != "YES" ]]; then
  printf 'Restore cancelled.\n'
  exit 1
fi

docker compose stop backend
trap 'docker compose start backend' EXIT
docker compose exec -T db psql -v ON_ERROR_STOP=1 -U inua -d postgres \
  -c 'DROP DATABASE IF EXISTS inua WITH (FORCE);' \
  -c 'CREATE DATABASE inua OWNER inua;'
gzip -dc -- "$1" | docker compose exec -T db psql -v ON_ERROR_STOP=1 -U inua -d inua
printf 'Restore finished.\n'
