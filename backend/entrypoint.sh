#!/bin/sh
set -e
flask --app run db upgrade
flask --app run seed
flask --app run load-content
exec gunicorn -b 0.0.0.0:${PORT:-5000} -w ${WEB_CONCURRENCY:-2} --access-logfile - run:app
