"""Tool-calling agent. The model chooses tools; tools read and write real data. There is deliberately NO apply tool."""
import json
from ..extensions import db
from ..models import Job
from .tools import course_for, done_ids, job_dict, search_jobs, build_cv, eval_answer, plan
from .provider import chat_tools
from .prompts import AGENT_SYS

MODES = {"remote", "hybrid", "on-site", "gig", "internship"}
NEXT = {"learn", "work", "job", "cv", "interview", "business", "add_skills", "prepare_cv"}

def _s(v, n=2000): return str(v)[:n]

def get_profile(u, a): return {"skills": u.skills, "prefs": u.prefs, "cv_missing": build_cv(u)["missing"], "lessons_done": len(done_ids(u)), "context": u.ctx}
def find_jobs(u, a):
    m = a.get("mode") if a.get("mode") in MODES else None
    return {"jobs": [{k: j[k] for k in ("id", "title", "employer", "mode", "match", "next_step")} for j in search_jobs(u, m)[:5]]}
def explain_match(u, a):
    j = Job.query.filter_by(id=int(a.get("job_id", 0)), approved=True).first()
    return job_dict(u, j) if j else {"error": "job not found"}
def recommend_course(u, a):
    c = course_for(_s(a.get("skill", ""), 60))
    return {"course": {"id": c.id, "title": c.title, "lessons": [l.title for l in c.lessons]}} if c else {"error": "no course for that skill"}
def add_skills(u, a):
    new = [_s(s, 60) for s in a.get("skills", []) if isinstance(s, str)][:10]
    u.skills = list(dict.fromkeys([*(u.skills or []), *new])); db.session.commit(); return {"skills": u.skills}
def save_cv_fields(u, a):
    u.cv = {**(u.cv or {}), **{k: _s(a[k]) for k in ("role", "experience", "education", "projects", "certifications") if k in a}}; db.session.commit(); return build_cv(u)
def get_cv(u, a): return build_cv(u)
def evaluate_answer(u, a):
    t = _s(a.get("answer", "")).strip()
    return eval_answer(t) if len(t.split()) >= 3 else {"error": "answer too short"}
def save_business_answers(u, a):
    d = {k: _s(a[k], 500) for k in ("what", "who", "where", "cost", "price", "marketing") if k in a}
    for k in ("cost", "price"):
        if k in d:
            try: float(d[k])
            except ValueError: return {"error": f"{k} must be a number"}
    u.biz = {**(u.biz or {}), **d}; db.session.commit(); return plan(u.biz)
def suggest_next(u, a): return {"ok": a.get("type") in NEXT}

def _t(name, desc, props=None, req=()):
    return {"type": "function", "function": {"name": name, "description": desc, "parameters": {"type": "object", "properties": props or {}, "required": list(req)}}}
STR = {"type": "string"}
REG = {
 "get_profile": (get_profile, _t("get_profile", "Get the user's skills, preferences, missing CV fields and progress.")),
 "search_jobs": (find_jobs, _t("search_jobs", "Rank real job opportunities for this user by skill match, with gaps and next step.", {"mode": {"type": "string", "enum": sorted(MODES)}})),
 "explain_match": (explain_match, _t("explain_match", "Match, gap and next step for one job.", {"job_id": {"type": "integer"}}, ["job_id"])),
 "recommend_course": (recommend_course, _t("recommend_course", "Find the course that teaches a missing skill.", {"skill": STR}, ["skill"])),
 "add_skills": (add_skills, _t("add_skills", "Add skills the user explicitly said they have. Never add skills they did not state.", {"skills": {"type": "array", "items": STR}}, ["skills"])),
 "save_cv_fields": (save_cv_fields, _t("save_cv_fields", "Save CV facts exactly as the user provided them. The CV name comes from the user's profile.", {k: STR for k in ("role", "experience", "education", "projects", "certifications")})),
 "get_cv": (get_cv, _t("get_cv", "Get the current CV and what is still missing.")),
 "evaluate_answer": (evaluate_answer, _t("evaluate_answer", "Score an interview answer the user gave.", {"answer": STR}, ["answer"])),
 "save_business_answers": (save_business_answers, _t("save_business_answers", "Save business answers the user gave; returns the plan or the next missing question.", {k: STR for k in ("what", "who", "where", "cost", "price", "marketing")})),
 "suggest_next": (suggest_next, _t("suggest_next", "Tell the app which single next step to show the user.", {"type": {"type": "string", "enum": sorted(NEXT)}, "id": {"type": "integer"}}, ["type"])),
}
from ..services.learning import plan_for_goal
from ..services.interview import questions_for


def create_learning_plan(u, a):
    return plan_for_goal(u, _s(a.get("goal", ""), 300))


def get_interview_questions(u, a):
    j = Job.query.filter_by(id=int(a.get("job_id", 0)), approved=True).first() if a.get("job_id") else None
    return {"questions": questions_for(j)}


REG["create_learning_plan"] = (create_learning_plan, _t("create_learning_plan", "Build an ordered lesson path for a learning goal, using the user's saved progress.", {"goal": STR}, ["goal"]))
REG["get_interview_questions"] = (get_interview_questions, _t("get_interview_questions", "Interview practice questions, tailored to a job when job_id is given.", {"job_id": {"type": "integer"}}))
TOOL_SCHEMAS = [v[1] for v in REG.values()]

def run_agent(u, text, history=None, max_steps=5):
    prefs = u.prefs or {}
    sysmsg = AGENT_SYS + f"\nUser language: {'Kiswahili' if prefs.get('language') == 'sw' else 'English'}. " + ("Use very simple words. " if prefs.get("simple_language") else "") + ("Give short step-by-step answers. " if prefs.get("step_by_step") else "")
    msgs = [{"role": "system", "content": sysmsg}] + [{"role": h["role"], "content": _s(h["content"], 1000)} for h in (history or [])[-6:] if isinstance(h, dict) and h.get("role") in ("user", "assistant") and h.get("content")] + [{"role": "user", "content": text}]
    used, nxt = [], None
    for _ in range(max_steps):
        m = chat_tools(msgs, TOOL_SCHEMAS)
        if m is None: return None
        calls = m.get("tool_calls")
        if not calls: return {"message": m.get("content") or "", "next": nxt, "tools_used": used, "mode": "agent"}
        msgs.append(m)
        for c in calls:
            name = c["function"]["name"]
            try:
                if name not in REG: raise KeyError("unknown tool")
                args = json.loads(c["function"].get("arguments") or "{}")
                res = REG[name][0](u, args if isinstance(args, dict) else {})
                if name not in used: used.append(name)
                if name == "suggest_next" and res.get("ok"): nxt = {"type": args["type"], **({"job_id": args["id"]} if args.get("id") else {})}
            except Exception as e:
                db.session.rollback(); res = {"error": "tool failed: " + type(e).__name__}
            msgs.append({"role": "tool", "tool_call_id": c.get("id", ""), "content": json.dumps(res)[:3000]})
    return {"message": "I could not finish that. Please try again or use the Learn, Work and Grow pages.", "next": nxt, "tools_used": used, "mode": "agent"}
