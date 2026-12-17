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
    return jsonify(jobs=search_jobs(g.user, request.args.get("mode")))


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
    if job.sample:
        return jsonify(error="This is a sample listing, not a real vacancy, so you cannot apply. Real jobs appear here when employers post them."), 400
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
