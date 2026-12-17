"""PERCEIVE intent -> RETRIEVE app data via tools -> REASON -> PLAN next action. LLM only for open questions."""
import re, json
from ..models import Course
from .tools import search_jobs
from .provider import llm
from .prompts import SYS

def intent_of(t):
    t=t.lower()
    for k,p in [("interview",r"interview|usaili"),("cv",r"\bcv\b|resume"),("business",r"business|biashara|start my own"),("work",r"job|work|kazi|remote|employ"),("learn",r"learn|course|lesson|know nothing|skill"),("language",r"kiswahili|translate|simplif|explain")]:
        if re.search(p,t): return k
    return "unknown"

def handle(u, t, history=None):
    """AI agent first (it chooses tools). If the provider is missing or fails, deterministic rules handle known intents; otherwise None (caller returns 503)."""
    from .provider import configured
    from .agent import run_agent
    it = intent_of(t)
    if configured():
        r = run_agent(u, t, history)
        if r is not None: return {**r, "intent": it}, it
    out, it = _rules(u, t, it)
    if out is not None: out["mode"] = "rules"
    return out, it

def _rules(u, t, it):
    out = {"intent": it, "prefs": u.prefs}
    if it == "work":
        jobs = search_jobs(u, "remote" if re.search(r"remote", t, re.I) else None)[:3]
        if not jobs:                                   # a real launch starts with no listings: say so, and keep the person moving
            out.update(jobs=[], message="There are no jobs listed yet. Employers are still joining. A good use of the time is to build a skill in Learn, so you are ready when jobs appear.", next={"type": "learn"})
        elif not u.skills:
            out.update(jobs=jobs, message="No skills on your profile yet. Add your skills so I can rank jobs.", next={"type": "add_skills"})
        else:
            best = jobs[0]
            sample = " This is a sample listing, not a real vacancy." if best.get("sample") else ""
            out.update(jobs=jobs, message=f"Best match: {best['title']} ({best['match']['score']}/{best['match']['total']} skills)." + sample, next=best["next_step"])
    elif it == "learn":
        c = Course.query.filter(Course.title.ilike("%marketing%")).first() if re.search(r"marketing", t, re.I) else Course.query.first()
        out.update(level="beginner" if re.search(r"know nothing|beginner", t, re.I) else "unspecified", course={"id": c.id, "title": c.title}, message=f"Start with {c.title}.", next={"type": "learn", "course_id": c.id})
    elif it in ("cv", "interview", "business"):
        out.update(next={"type": it}, message={"cv": "I'll build your CV only from what you tell me.", "interview": "Let's practise with feedback.", "business": "I'll ask one question at a time."}[it])
    else:
        a = llm(t + "\nUser context: " + json.dumps({"skills": u.skills, "prefs": u.prefs}), SYS)
        if a is None: return None, it
        out["message"] = a
    return out, it
