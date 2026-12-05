# AI tools (generated from backend/app/ai/agent.py)
The agent can call only these functions. Each runs server-side as the signed-in user, validates its input and touches only that user's data. There is deliberately no tool that applies for a job, declines a candidate or deletes anything.

| Tool | What it does |
|---|---|
| `get_profile` | Get the user's skills, preferences, missing CV fields and progress. |
| `search_jobs` | Rank real job opportunities for this user by skill match, with gaps and next step. |
| `explain_match` | Match, gap and next step for one job. |
| `recommend_course` | Find the course that teaches a missing skill. |
| `add_skills` | Add skills the user explicitly said they have. Never add skills they did not state. |
| `save_cv_fields` | Save CV facts exactly as the user provided them. |
| `get_cv` | Get the current CV and what is still missing. |
| `evaluate_answer` | Score an interview answer the user gave. |
| `save_business_answers` | Save business answers the user gave; returns the plan or the next missing question. |
| `suggest_next` | Tell the app which single next step to show the user. |
| `create_learning_plan` | Build an ordered lesson path for a learning goal, using the user's saved progress. |
| `get_interview_questions` | Interview practice questions, tailored to a job when job_id is given. |
