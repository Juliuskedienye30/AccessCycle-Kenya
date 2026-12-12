# Deployment
## Staging first
1. Provision a server with Docker and a domain with HTTPS (Caddy, nginx or your host's TLS).
2. Copy `.env.production.example` to `.env` next to `docker-compose.yml`. Replace the database password and secret key, and set the public frontend/API URLs and CORS origin. Add AI and SMTP settings if those services will be used.
3. Run `python3 scripts/check_env.py` and fix any errors before deploying. It checks secrets and the HTTPS origins; warnings describe optional services that are not configured.
4. Run `docker compose up --build`. The backend container runs `flask db upgrade` and `flask seed` before starting gunicorn, and exposes `/api/health`.
5. Create the first admin: register through the site, then `docker compose exec backend flask --app run grant-admin you@example.org`.
6. Walk through register, login, reset password, learn, work, CV, interview, grow, employer post and admin approve.

## Changing the database
Edit models, then `flask --app run db migrate -m "describe change"`, review the file in `backend/migrations/versions/`, commit it, and deploy (the entrypoint applies it).

## Before real users
Schedule `bash scripts/backup.sh` (for example, nightly). It retains 14 days locally; copy backups to separate storage and test restores with `bash scripts/restore.sh path/to/backup.sql.gz` on staging. A restore replaces all database data and requires typing `YES`. Also configure uptime monitoring on `/api/health`, error tracking (e.g. Sentry), HTTPS only, SMTP for password reset, and stage-test every item in docs/SECURITY.md "Known gaps".
