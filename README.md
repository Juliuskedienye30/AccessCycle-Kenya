# INUA AI — Learn. Work. Grow.
Accessible AI companion for learning, jobs and small business. Flask + SQLAlchemy backend, React + Vite frontend.

## Run locally
    cd backend && python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
    python -m unittest discover -s tests      # 18 tests
    python app.py                             # API :5000 (seeds 8 jobs, 5 courses)
    cd ../frontend && npm ci && cp .env.example .env && npm run dev   # :5173
Make an admin: register normally, then `cd backend && flask --app run grant-admin you@example.org`.

## Production
Set `APP_ENV=production`, strong `SECRET_KEY`, `POSTGRES_PASSWORD`, `CORS_ORIGINS` (frontend origin), `VITE_API_URL` (public API URL), then `docker compose up --build`. The backend refuses to start with the default secret in production. Apply Alembic migrations with `AUTO_CREATE_DB=0 flask --app run db upgrade` from `backend/` when deploying schema changes.

## AI
Optional. Set `AI_API_KEY`, `AI_MODEL` (and `AI_VISION_MODEL` for images, `AI_BASE_URL` for any OpenAI-compatible provider). Without them: jobs, matching, lessons, CV, business plan and rule-based interview feedback still work; simplify, translate and poster analysis return a clear "unavailable" message. Nothing is fabricated.

## Safety rules in code
CV uses only user-provided facts and lists what is missing. Applications need explicit confirmation. Employers see skills and match only, never accessibility preferences. Disability is never a ranking input. Sign-language translation is not implemented.

## How the AI agent works
With `AI_API_KEY` + `AI_MODEL` set (any OpenAI-compatible provider with function calling), `/api/ai/chat` runs a tool-calling agent (`backend/app/ai/agent.py`). The model decides which tools to call: `get_profile`, `search_jobs`, `explain_match`, `recommend_course`, `add_skills`, `save_cv_fields`, `get_cv`, `evaluate_answer`, `save_business_answers`, `suggest_next`. Tools read and write real data; the model writes the conversation, asks one question at a time, extracts skills, CV facts and business answers from what the user says, adapts language and wording, and picks the single next step shown in the UI. Capped at 5 tool steps per message. There is deliberately no apply tool: applying always needs the user's checkbox and button.
If the provider is missing or fails, deterministic rules handle known requests (marked `mode: rules`) and open questions return a clear unavailable message. Tested with a scripted local model server (backend/tests/fake_llm.py); NOT yet tested against a live model, so run a real conversation before launch.

## Where AI is used (and what happens when it is off)
| Feature | With AI provider | Without provider |
|---|---|---|
| Companion chat | Answers open questions using your profile | Job, learning, CV, interview and business requests still route from your real data; open questions show "temporarily unavailable" |
| Job explanation | Rewrites the match in your language and simple-wording preference | Built from profile + job data (labelled) |
| Job assistance | Summarizes listings, drafts cover letters from user-provided facts, suggests accessibility questions | Clear unavailable message |
| Lesson Simplify / Kiswahili / English / Example | Works | Clear unavailable message |
| Job poster image | Vision reads the text, then INUA matches skills and recommends a lesson | Clear failure message, no fake result |
| CV summary draft | Uses ONLY your supplied facts | Unavailable message |
| Interview feedback | Rule-based scores plus an AI strength and improvement note | Scores only |
Every AI call receives only what that feature needs, and failures never produce invented content.

## Project structure
    backend/app/{models,services,routes,ai,security.py,seed.py}   data / logic / HTTP / AI kept apart
    frontend/src/{layouts,pages/{public,individual,employer,admin},components,hooks,context,api,styles,tests}
    docs/  .github/workflows/ci.yml  frontend/e2e/screenshots.py
Tests: `cd backend && python -m unittest discover -s tests` (72) and `cd frontend && npm test` (30).

## Layout
Public pages: sticky top navbar (collapses to a Menu button under 760px) and a footer. Signed-in app: left sidebar on desktop, fixed 5-item bottom nav on mobile, no footer; floating "Ask INUA" companion (panel on desktop, bottom sheet on mobile, Esc closes). Employer and Admin get a role-specific sidebar and no companion.

## Implemented / limits
Implemented: auth+roles, preferences applied (large text, contrast, simple lessons), goal-first home, companion with voice/read-aloud/image upload, learn, work+matching+gap, CV, interview, business plan, apply, employer, admin.
Not implemented: Kiswahili interface text (AI replies need provider), AI-written CV/interview feedback, formal screen-reader audit.

Partner job feeds use an authorized, provider-independent JSON import; there is no provider connector or automatic scraping. Jobs require admin approval, accessibility claims are shown as reported until verified, and partner applications stay on the original posting. See [docs/JOB_FEEDS.md](docs/JOB_FEEDS.md).

## Roles and pages
The public landing page now introduces INUA’s learning, work and business support, includes a goal-first start flow, and adapts its layout for phones and desktops.
Public: `/`, `/how-it-works`, `/accessibility`, `/privacy`, `/contact`, `/login`, `/register`, `/forgot`, `/reset`.
Individual (`/app/*`): welcome (preferences), Home, Learn (goal-based path, lessons), Work (14 jobs, matching, apply with review, report), CV, Interview (job-specific), Grow, Profile.
Employer (`/employer/*`): Jobs, post/edit/close job with AI wording help, Candidates (skills only), Company.
Admin (`/admin/*`): Overview, Users, Employers, Jobs, Learning editor, Reports.
Not built: employer-candidate messaging, admin platform settings, CV file export beyond text/print.

## Demo and competition
`flask --app run load-content && flask --app run seed-demo` creates learner, employer and admin demo accounts (password printed). It refuses to run in production. See docs/COMPETITION_KIT.md and docs/HACKATHON_DEMO.md.
New: hands-free voice commands, one-tap experience modes, verifiable course certificates (`/verify/<code>`), name on profile.

## Production notes
See DEPLOYMENT.md and docs/SECURITY.md. Migrations live in backend/migrations (Alembic). The backend has rate limiting, revocable tokens, password reset by email (needs SMTP), account deletion, upload hardening, per-user AI quotas, request logging, a health endpoint and security headers. Read the 'Known gaps' list before launching.
