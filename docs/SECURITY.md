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
- PostgreSQL and the Docker images were not run in the environment where this was built. Run `docker compose up --build` on a staging server first.
- Tokens are stored in localStorage; an XSS bug would expose them. The CSP and escaped rendering reduce the risk; moving to httpOnly cookies is a worthwhile next step.
- No backups are configured. Schedule PostgreSQL backups and test a restore.
