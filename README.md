# INUA AI: Learn. Work. Grow.
An accessible AI companion for persons with disabilities. People say what they want (a job, a skill, a business). INUA adapts to how they like to communicate, then guides them through deep courses with exams and certificates, job matching, a truthful CV, interview practice and a business plan. They stay in control: nothing is sent without their confirmation.

**Stack:** React + Vite, Flask + SQLAlchemy, PostgreSQL (SQLite for development), Caddy, Docker. Optional AI through any OpenAI-compatible provider.

## Run it on your computer
    cd backend && python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
    python run.py                                   # API on :5000, creates the database, adds courses and labelled sample jobs
    cd ../frontend && npm ci && cp .env.example .env && npm run dev      # website on :5173
Optional demo accounts for presentations: `cd backend && flask --app run seed-demo` (password is printed).
Make an administrator: register, then `flask --app run grant-admin you@example.org`.

## Put it on the internet
Read **DEPLOYMENT.md**, then **docs/LAUNCH_CHECKLIST.md**. In short: `.env.production.example` to `.env`, `python3 scripts/check_env.py`, `docker compose up -d --build`.

## What is inside
- `backend/app/`: models, services (matching, CV, interview, learning), routes (one file per area), `ai/` (tool-calling agent, provider), security, uploads, migrations in `backend/migrations`.
- `backend/content/`: the 5 courses as JSON (60 modules planned, 8 fully written). See docs/CURRICULUM.md.
- `frontend/src/`: layouts, pages (public, learner, employer, admin), components, voice commands, picture slots (`images.js`). Pictures live in `frontend/public/images` (docs/IMAGES.md).
- `deploy/Caddyfile`, `docker-compose.yml`, `scripts/` (secrets, environment check, backup, restore).

## Checks
    cd backend && python -m unittest discover -s tests                     # 74 tests (SQLite)
    TEST_DATABASE_URL=postgresql://user:pw@host/db python -m unittest discover -s tests   # the same on PostgreSQL
    cd frontend && npm test && npm run build                              # 34 tests
Responsive, tap-target and contrast audits: `frontend/e2e/`, results in docs/RESPONSIVE_AUDIT.md.

## How the AI behaves
With `AI_API_KEY` and `AI_MODEL` set, a tool-using agent chooses among a fixed set of safe functions (docs/AI_TOOLS.md). It cannot apply for jobs, decline anyone or delete anything. Without a key, or if the provider fails, plain rules answer known requests and the app says plainly when AI is unavailable. It never invents output. Details: docs/AI_SAFETY.md.

## Honest status
Built and tested: everything above. Not done: sign-language translation (not claimed), Kiswahili menus (AI replies can be Kiswahili), 52 of 60 course modules still to be written, employer-candidate messaging, email verification at sign-up, two-factor sign-in, an independent security review, testing with disabled users and screen readers. See docs/SECURITY.md and docs/ACCESSIBILITY.md.

## Documents
DEPLOYMENT.md, docs/LAUNCH_CHECKLIST.md, docs/SECURITY.md, docs/ACCESSIBILITY.md, docs/RESPONSIVE_AUDIT.md, docs/AI_SAFETY.md, docs/AI_TOOLS.md, docs/ARCHITECTURE.md, docs/CURRICULUM.md, docs/IMAGES.md, docs/API.md, docs/DATABASE_SCHEMA.md, docs/COMPETITION_KIT.md, docs/HACKATHON_DEMO.md.
