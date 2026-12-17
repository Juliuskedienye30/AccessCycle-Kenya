# Architecture
One user context (skills, accessibility preferences, progress) feeds every module.

    Input (text / voice / image) -> routes/ai.py -> ai/orchestrator.py
      PERCEIVE  agent.py: the model reads the message, history and preferences (rules fallback: intent_of())
      RETRIEVE  ai/tools.py -> services/* -> real database rows
      REASON    matching, skill gap, course recommendation (plain code, testable)
      PLAN      one "next" action returned to the UI
      ASSIST    ai/provider.py only for open questions, simplify, translate, image reading, summaries
      ADAPT     preferences (language, simple wording, audio) change responses

backend/app/{models,services,routes,ai} keep data, logic, HTTP and AI separate. frontend/src/{layouts,pages,components,hooks,context,api} do the same for the UI.

## Deployment shape
Internet -> Caddy (HTTPS) -> /api/* to the Flask API (gunicorn), every other path to the website (nginx). The API talks to PostgreSQL. Only Caddy has public ports.
