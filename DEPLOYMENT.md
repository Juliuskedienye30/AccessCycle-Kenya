# Deploying INUA AI
One server, one address. Docker runs PostgreSQL, the API, the website and Caddy, which gets and renews the HTTPS certificate by itself. Only Caddy is reachable from the internet.

## What you need
- A small Linux server (Ubuntu 22.04 or 24.04, 2 GB of memory is enough to start) and its IP address.
- A domain name, with an **A record** pointing to the server's IP. Open ports **80 and 443** in the server's firewall.
- Optional but strongly recommended: an AI provider key (see `.env.production.example`) and SMTP details so password-reset emails can be sent.

## Steps
1. **Install Docker** on the server: `curl -fsSL https://get.docker.com | sh`
2. **Copy the project** to the server (`git clone ...` or upload the zip and unzip it), then `cd` into it.
3. **Create your settings:** `cp .env.production.example .env`, then run `sh scripts/generate-secrets.sh` and paste the two values into `.env`. Fill in `DOMAIN`, `CONTACT_EMAIL`, SMTP and AI settings. Never commit `.env`.
4. **Check it:** `python3 scripts/check_env.py`. Fix every ERROR. Read each WARNING and decide.
5. **Start:** `docker compose up -d --build`. The first start applies the database migrations and loads the courses automatically. Watch with `docker compose logs -f backend`.
6. **Make the first administrator:** open `https://your-domain`, register normally, then run `docker compose exec backend flask --app run grant-admin you@example.org`.
7. **Check it works:** `https://your-domain/api/health` should show `{"status":"ok"}`. Then work through `docs/LAUNCH_CHECKLIST.md`.

## Every day
- **Backups:** `crontab -e` and add `0 2 * * * cd /path/to/inua && sh scripts/backup.sh`. Also copy `backups/` to a different machine or storage account. **Practise a restore** (`sh scripts/restore.sh backups/<file>.sql.gz`) on a spare server before you need it.
- **Watching:** point a free uptime monitor at `/api/health`. Logs: `docker compose logs --tail 200 backend caddy`.
- **Updating:** pull or upload the new version, then `docker compose up -d --build`. Migrations run automatically. Take a backup first. To roll back, restore the backup and start the previous version.
- **Changing the database design:** change the models, run `flask --app run db migrate -m "what changed"` inside `backend/`, read the file it creates in `migrations/versions/` (it must work on PostgreSQL and SQLite), commit it, deploy.

## Staging and sample jobs
Real launches start with **no jobs** until employers post them, and the site says so politely. For a staging or training server you can set `SEED_SAMPLE_JOBS=1`: it adds clearly labelled sample listings that nobody can apply to. To clear them later: sign in as admin, open **Jobs**, press **Remove sample jobs** (or call `DELETE /api/admin/jobs/sample`). Demo accounts (`flask --app run seed-demo`) are refused in production.

## Without Docker
Run `backend/` with `gunicorn run:app` (settings from `backend/.env.example`), `flask --app run db upgrade && flask --app run seed && flask --app run load-content` once, build the website with `npm ci && npm run build` and serve `frontend/dist` from any web server, sending `/api/*` to the backend and every other path to `index.html`.

## What has and has not been tested
Tested by the person who built this package: all backend tests on **SQLite and PostgreSQL 16**; migrations on a fresh and on a populated PostgreSQL database; gunicorn behind **Caddy 2.6** with the website and API on one address, driven by a real browser; the environment checker.
**Not tested** (no Docker in the build environment): the Docker images and the compose file themselves, and certificate issuance for your real domain. The `docker-smoke` job in `.github/workflows/ci.yml` builds and tests the stack on its first run. **Do your first deployment on a staging server.**
