import re, os, json
from flask import Blueprint, request, jsonify, g
from ..extensions import db
from ..models import *
from ..security import auth
from ..ratelimit import hit
from ..ai.provider import llm
from ..ai.prompts import SYS
from ..services.matching import match, course_for, done_ids, job_dict, search_jobs
from ..services.cv import build_cv
from ..services.interview import eval_answer, questions_for
from ..services.learning import plan_for_goal
from ..services.accessibility import clean_prefs
bp = Blueprint("jobs", __name__)

@bp.get("/api/jobs")
@auth()
def jobs():
    accessibility = request.args.get("accessibility")
    if accessibility not in (None, "verified", "reported"):
        return jsonify(error="Accessibility filter must be verified or reported"), 400
    return jsonify(jobs=search_jobs(g.user, request.args.get("mode"), accessibility))


def _open_job(jid):
    return Job.query.filter_by(id=jid, approved=True, closed=False).first_or_404()


@bp.get("/api/jobs/<int:jid>")
@auth()
def job(jid):
    j = _open_job(jid)
    g.user.ctx = {**(g.user.ctx or {}), "job_id": jid}
    db.session.commit()
    return jsonify(job_dict(g.user, j))


@bp.post("/api/jobs/<int:jid>/apply")
@auth("individual")
def apply(jid):
    """Human-in-the-loop: nothing is submitted unless the request carries confirm=true from the review screen."""
    job = _open_job(jid)
    if job.source_type == "partner":
        return jsonify(error="Apply on the original partner posting using its source link."), 400
    if (request.get_json(silent=True) or {}).get("confirm") is not True:
        return jsonify(error="Please review and confirm before applying"), 400
    if Application.query.filter_by(user_id=g.user.id, job_id=jid).first():
        return jsonify(error="Already applied"), 409
    db.session.add(Application(user_id=g.user.id, job_id=jid))
    db.session.commit()
    return jsonify(status="submitted"), 201


@bp.get("/api/jobs/<int:jid>/explain")
@auth()
def explain(jid):
    j = _open_job(jid)
    m = match(g.user, j)
    c = course_for(m["gap"][0]) if m["gap"] else None
    base = f"This is a {j.mode} role: {j.title} at {j.employer}. It asks for {', '.join(j.skills)}. You have {len(m['matched'])} of {m['total']}" + (f" ({', '.join(m['matched'])})." if m["matched"] else ".")
    base += (f" Missing: {', '.join(m['gap'])}. Next step: the {c.title} course." if m["gap"] else " You meet all listed skills. Next step: prepare your CV.")
    prefs = g.user.prefs or {}
    a = llm("Rewrite this for the user in " + ("Kiswahili" if prefs.get("language") == "sw" else "English") + (", very simple words" if prefs.get("simple_language") else "") + ". Keep every fact exactly:\n" + base, SYS)
    db.session.add(Interaction(user_id=g.user.id, intent="explain", used_llm=bool(a)))
    db.session.commit()
    return jsonify(text=a or base, source="ai" if a else "rules")


@bp.post("/api/jobs/<int:jid>/assist")
@auth("individual")
def applicant_assist(jid):
    from ..ai.limits import over_quota
    job = _open_job(jid)
    action = (request.get_json(silent=True) or {}).get("action")
    if action not in ("summarize", "cover_letter", "accessibility_questions"):
        return jsonify(error="Choose a supported job assistance action"), 400
    if action == "cover_letter" and not ((g.user.cv or {}) or g.user.skills):
        return jsonify(error="Add your CV details or skills before drafting a cover letter"), 400
    if over_quota(g.user):
        return jsonify(error="Daily AI limit reached. Try again tomorrow."), 429

    context = {
        "job": {"title": job.title, "employer": job.employer, "location": job.location, "mode": job.mode,
                "skills": job.skills, "description": job.description, "requirements": job.requirements,
                "accessibility_details": job.accessibility_details or "The listing does not state accessibility details.",
                "accessibility_status": "verified" if job.accessibility_verified else "employer-reported" if job.accessibility_details else "not stated"},
    }
    if action == "summarize":
        matched = match(g.user, job)
        context["applicant_skills"] = {"skills": g.user.skills or [], "matched": matched["matched"], "missing": matched["gap"]}
        prompt = "Give this applicant a plain-language job summary. Include the main work, required skills, matching and missing skills from the profile, and exactly what the listing says about accessibility. Clearly say when accessibility is not stated. Do not infer job suitability or invent facts.\n"
    elif action == "cover_letter":
        context["applicant_facts"] = {"cv": g.user.cv or {}, "skills": g.user.skills or []}
        prompt = "Draft a concise cover letter for this job using only the applicant facts provided. Do not invent qualifications, employers, dates, achievements, disability details, or accommodation needs. Keep it editable and label it as a draft.\n"
    else:
        prompt = "Suggest three polite questions the applicant may choose to ask about the hiring process and workplace accessibility. Use only the listing facts; if accommodations are not stated, say that they are unknown. Do not assume the applicant has a disability or needs an accommodation.\n"

    answer = llm(prompt + json.dumps(context, ensure_ascii=False), SYS)
    db.session.add(Interaction(user_id=g.user.id, intent=f"job_{action}", used_llm=bool(answer)))
    db.session.commit()
    if answer is None:
        return jsonify(error="INUA AI is temporarily unavailable. You can still review the job details and apply on the source site."), 503
    return jsonify(text=answer, action=action, note="AI draft only. Review it and edit anything before using it.")


@bp.post("/api/jobs/<int:jid>/report")
@auth()
def report(jid):
    j = Job.query.get_or_404(jid)
    ok, _ = hit(f"report:{g.user.id}", 10, 86400)
    if not ok:
        return jsonify(error="Too many reports today"), 429
    reason = str((request.get_json(silent=True) or {}).get("reason", "")).strip()
    if len(reason) < 5:
        return jsonify(error="Please say what is wrong (at least 5 characters)"), 400
    db.session.add(Report(reporter_id=g.user.id, job_id=j.id, reason=reason[:500]))
    db.session.commit()
    return jsonify(ok=True), 201


@bp.get("/api/applications")
@auth("individual")
def my_applications():
    rows = Application.query.filter_by(user_id=g.user.id).order_by(Application.created_at.desc())
    out = []
    for a in rows:
        j = db.session.get(Job, a.job_id)
        out.append({"id": a.id, "job_id": a.job_id, "title": j.title if j else "(removed)", "employer": j.employer if j else "", "status": a.status, "note": a.note if a.status == "declined" else None})
    return jsonify(applications=out)
