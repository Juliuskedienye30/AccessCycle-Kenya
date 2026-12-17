#!/bin/sh
# Start-up order: apply database migrations, make sure the courses exist, load the curriculum, then serve.
set -e
flask --app run db upgrade
flask --app run seed
flask --app run load-content
exec gunicorn -b 0.0.0.0:${PORT:-5000} -w ${WEB_CONCURRENCY:-2} --timeout 60 --graceful-timeout 30 --access-logfile - run:app
