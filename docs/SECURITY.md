# Security
| Area | What is in place | Tested |
|---|---|---|
| Passwords | Hashed (werkzeug), min 10 chars, not all digits, not the email name | yes |
| Brute force | Login limited to 8 attempts per email and 30 per IP per 15 min; register and reset limited too | yes |
| Sessions | Signed tokens, 7 day expiry (configurable), revoked on password change, reset and "sign out everywhere" | yes |
| Password reset | One-hour single-use link by email, identical answer for unknown emails | yes |
| Authorisation | Roles enforced on the server for every protected route | yes |
| Uploads | Size cap, Pillow decode, PNG/JPEG/WebP only, pixel cap, re-encoded (metadata dropped) | yes |
| AI cost | Per-user daily cap (AI_DAILY_LIMIT), retries only on transient errors | yes |
| Data rights | Self-service account deletion; usage records anonymised | yes |
| Headers | nosniff, frame deny, no-referrer, CSP, HSTS in production, nginx CSP for the SPA | headers tested on API |
| Errors/logging | No stack traces to users; request ids; no bodies, tokens or query strings logged | yes |
| Production guard | App refuses to start with a weak SECRET_KEY | yes |

## Added with the product layer
Suspending a user revokes their sessions at once; employers see skills only and contact details appear only after a shortlist; declining a candidate requires a human reason; job reports go to moderators; admins cannot suspend or delete themselves.

## Known gaps (do before real users)
- Rate limits are per process (see backend/app/ratelimit.py). Use Redis or a gateway for multiple workers or servers.
- No email verification at signup, no two-factor authentication.
- No independent penetration test or dependency audit has been done. Run `pip-audit` and `npm audit` in CI.
- The Docker images and compose file were not run where this was built (no Docker there). The code, migrations and all tests were run on PostgreSQL 16, and the one-address setup through Caddy was run in a browser. The CI job `docker-smoke` builds the containers on its first run. Deploy to a staging server first.
- Tokens are stored in localStorage; an XSS bug would expose them. The CSP and escaped rendering reduce the risk; moving to httpOnly cookies is a worthwhile next step.
- No backups are configured. Schedule PostgreSQL backups and test a restore.

## Production hygiene added in the final pass
Dependencies are pinned to the tested versions. The database driver is chosen explicitly (a mismatch would have stopped the first start). Sample jobs are flagged, cannot be applied to and are off in production. The website and API share one address, so no cross-site settings can be misconfigured. `scripts/check_env.py` blocks placeholder secrets before deployment.

## Dependency audit (run again before every release)
- `pip-audit -r backend/requirements.txt`: no known vulnerabilities in the pinned versions.
- `npm audit` (frontend): 0 vulnerabilities after upgrading React Router (open-redirect and slow-pattern advisories), Vite, Vitest and the React plugin. The site is built with Node 22.
- A clean install of `requirements.txt` in a fresh environment works and the whole backend suite passes inside it, on SQLite and PostgreSQL. (An earlier pin of a Pillow version that does not exist on the public package index would have broken the Docker build; it was caught by this check.)
