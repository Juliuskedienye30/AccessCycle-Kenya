# Launch checklist
Tick every box before you tell the public. Anything you cannot tick is a risk you are choosing to take.

## Technical
- [ ] `pip-audit -r backend/requirements.txt` and `npm audit` (in frontend/) re-run just before launch and understood
- [ ] `python3 scripts/check_env.py` says "Ready to deploy" and you have read every warning
- [ ] First deployment done on a staging server; `https://your-domain/api/health` shows ok
- [ ] Registered as a learner, an employer and an admin and walked the whole journey (learn, exam, certificate, post a job, apply, shortlist)
- [ ] Password-reset email arrives (SMTP works)
- [ ] AI key set and a real conversation, a poster upload and a translation tried; AI daily limit chosen
- [ ] Sample jobs are NOT present (Admin, Jobs shows none labelled "Sample listing") unless this is staging
- [ ] Backup runs on a schedule, is copied off the server, and a **restore has been practised**
- [ ] Uptime monitor on `/api/health`; someone is named to receive its alerts
- [ ] Server firewall allows only 80 and 443 (and SSH from your own address)
- [ ] `docker compose logs` read once: no repeated errors

## Content
- [ ] Course notes reviewed by a subject expert and by learners (8 of 60 modules are written so far; unwritten modules say so)
- [ ] Kenya-specific statements (registration, tax, permits, data protection) checked against official sources
- [ ] Contact email set (`CONTACT_EMAIL`) and monitored
- [ ] Pictures: photos have written consent, alt text is written, licences recorded (docs/IMAGES.md)

## Legal and privacy
- [ ] The Privacy page was read by someone who understands your legal duties (Kenya Data Protection Act, 2019): registration with the Data Protection Commissioner considered, a named contact for data requests
- [ ] You know where your data is stored, who your AI provider is, and have told users on the Privacy page
- [ ] Terms of use and a complaints route exist
- [ ] Certificates are described honestly as not accredited

## Accessibility and testing with people
- [ ] Tested with at least 5 people with different needs, with consent; top problems fixed
- [ ] Walked through with a screen reader (NVDA, VoiceOver or TalkBack) and with the keyboard only
- [ ] Tried on a low-cost Android phone on a slow connection
- [ ] Accessibility statement matches reality: no sign-language translation is claimed

## Operations
- [ ] Someone is responsible for moderating reported jobs and verifying employers
- [ ] A plan exists for a security problem (who decides, who tells users)
- [ ] Independent security review or at least `pip-audit` and `npm audit` run and understood
- [ ] A rollback plan was tried once

## Launch day
- [ ] Announce to a small group first; watch logs and health for a day
- [ ] Keep a recorded demo as a backup for presentations
