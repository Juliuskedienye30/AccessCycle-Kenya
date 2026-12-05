# Demo script
## Set up (5 minutes)
1. Backend and frontend running (README). Optional: AI_API_KEY and AI_MODEL in backend/.env for the full AI experience.
2. Register three accounts: an employer (choose "An employer"), an admin (register normally, then `flask --app run grant-admin boss@example.org`) and leave the individual for the live demo.
3. As the employer: Company, then Post a job. As admin: Jobs, then Approve (or Employers, then Verify, so later jobs publish at once).

## Journey 1: "I need a remote job" (individual, phone-size window)
1. Register. The welcome screen asks how INUA should work for you. Pick "Simple explanations" and "I prefer listening".
2. Profile: tick Communication, Customer service, Computer basics.
3. Home: type or speak "I need a remote job". INUA ranks jobs from real data (with an API key the agent decides which tools to run and shows "INUA used: search_jobs").
4. Open "Remote Customer Support Agent": match 3/4, gap CRM tools, next step Computer Basics. Press "Explain this job to me".
5. (AI configured) Ask INUA, upload a job poster: it reads the poster and compares skills.
6. Learn: complete the three Computer Basics lessons; the gap closes and the job becomes 4/4.
7. CV: answer the questions; nothing is invented, missing parts are flagged. Interview: choose the job and practise.
8. Job page: tick the review box, press Apply now. Work shows the status.
9. Employer: Candidates shows skills and match only; shortlist reveals contact details; declining requires a reason.

## Journey 2: "I want to start a business"
Grow: six questions, then plan, profit check and 30-day actions.

## What to say honestly
Rules handle matching and scoring so facts come from the database; the AI agent handles conversation and chooses tools. Without an API key INUA falls back to rules and says plainly when AI is unavailable. Sign-language translation is not provided.
