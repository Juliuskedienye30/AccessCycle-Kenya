# Deployment
## Staging first
1. Provision a server with Docker and a domain with HTTPS (Caddy, nginx or your host's TLS).
2. Create `.env` next to docker-compose.yml with: POSTGRES_PASSWORD, SECRET_KEY (`python -c "import secrets;print(secrets.token_hex(32))"`), CORS_ORIGINS, FRONTEND_URL, VITE_API_URL, and optionally AI_*, SMTP_*.
3. `docker compose up --build`. The backend container runs `flask db upgrade` and `flask seed` before starting gunicorn, and exposes `/api/health`.
4. Create the first admin: register through the site, then `docker compose exec backend flask --app run grant-admin you@example.org`.
5. Walk through register, login, reset password, learn, work, CV, interview, grow, employer post and admin approve.

## Changing the database
Edit models, then `flask --app run db migrate -m "describe change"`, review the file in `backend/migrations/versions/`, commit it, and deploy (the entrypoint applies it).

## Before real users
Backups with a tested restore, uptime monitoring on `/api/health`, error tracking (e.g. Sentry), HTTPS only, SMTP configured for password reset, a staging test of every item in docs/SECURITY.md "Known gaps".
