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
bp = Blueprint("employer", __name__)

MODES = {"remote", "hybrid", "on-site", "gig", "internship"}
LEVELS = {"entry", "intermediate", "senior"}
STATUSES = {"submitted", "shortlisted", "declined", "hired"}


def _clean_job(d):
    """Returns (values, error). Used by create and edit."""
    title = str(d.get("title", "")).strip()
    skills = d.get("skills")
    if not 3 <= len(title) <= 200:
        return None, "Give the job a title (3 to 200 characters)"
    if not isinstance(skills, list) or not 1 <= len(skills) <= 20 or not all(isinstance(s, str) and s.strip() for s in skills):
        return None, "List 1 to 20 required skills"
    mode = d.get("mode", "remote")
    level = d.get("experience_level", "entry")
    if mode not in MODES or level not in LEVELS:
        return None, "Invalid work mode or experience level"
    text = lambda k, n: str(d.get(k, ""))[:n]
    return dict(title=title, skills=[s.strip()[:60] for s in skills], mode=mode, experience_level=level, location=text("location", 120), description=text("description", 4000),
                requirements=text("requirements", 4000), category=text("category", 40), deadline=text("deadline", 20),
                accessibility_details=text("accessibility_details", 2000).strip()), None


def _own_job(jid):
    return Job.query.filter_by(id=jid, owner_id=g.user.id).first_or_404()


def _applicant(a):
    """Skills and match only. Accessibility preferences and disability information are never shared with employers."""
    u, j = db.session.get(User, a.user_id), db.session.get(Job, a.job_id)
    m = match(u, j)
    return {"application_id": a.id, "job_id": j.id, "job": j.title, "candidate": u.name or "Candidate", "skills": u.skills, "match": f"{m['score']}/{m['total']}",
            "matched": m["matched"], "gap": m["gap"], "status": a.status, "note": a.note,
            "contact": u.email if a.status in ("shortlisted", "hired") else None, "applied": a.created_at.date().isoformat() if a.created_at else None}


@bp.post("/api/employer/jobs")
@auth("employer")
def create_job():
    values, error = _clean_job(request.get_json(silent=True) or {})
    if error:
        return jsonify(error=error), 400
    job = Job(employer=(g.user.company or {}).get("name") or g.user.name or g.user.email, approved=g.user.verified, owner_id=g.user.id, **values)
    db.session.add(job)
    db.session.commit()
    return jsonify(id=job.id, status="published" if job.approved else "pending admin approval"), 201


@bp.get("/api/employer/jobs")
@auth("employer")
def my_jobs():
    return jsonify(jobs=[{"id": j.id, "title": j.title, "approved": j.approved, "closed": j.closed, "mode": j.mode, "applications": Application.query.filter_by(job_id=j.id).count()}
                         for j in Job.query.filter_by(owner_id=g.user.id).order_by(Job.id.desc())])


@bp.get("/api/employer/jobs/<int:jid>")
@auth("employer")
def my_job(jid):
    j = _own_job(jid)
    data = {k: getattr(j, k) for k in ("id", "title", "location", "mode", "skills", "description", "requirements", "experience_level", "category", "deadline", "approved", "closed", "accessibility_details")}
    return jsonify(job=data, applicants=[_applicant(a) for a in Application.query.filter_by(job_id=j.id)])


@bp.put("/api/employer/jobs/<int:jid>")
@auth("employer")
def edit_job(jid):
    j = _own_job(jid)
    values, error = _clean_job(request.get_json(silent=True) or {})
    if error:
        return jsonify(error=error), 400
    accessibility_changed = j.accessibility_details != values["accessibility_details"]
    for k, v in values.items():
        setattr(j, k, v)
    if accessibility_changed:
        j.accessibility_verified = False
        j.accessibility_evidence = None
    j.approved = g.user.verified          # edited listings are reviewed again unless the employer is verified
    db.session.commit()
    return jsonify(status="published" if j.approved else "pending admin approval")


@bp.post("/api/employer/jobs/<int:jid>/close")
@auth("employer")
def close_job(jid):
    _own_job(jid).closed = True
    db.session.commit()
    return jsonify(ok=True)


@bp.get("/api/employer/applications")
@auth("employer")
def my_apps():
    ids = [j.id for j in Job.query.filter_by(owner_id=g.user.id)]
    return jsonify(applications=[_applicant(a) for a in Application.query.filter(Application.job_id.in_(ids)).order_by(Application.id.desc())] if ids else [])


@bp.post("/api/employer/applications/<int:aid>/status")
@auth("employer")
def set_status(aid):
    a = db.get_or_404(Application, aid)
    if db.session.get(Job, a.job_id).owner_id != g.user.id:
        return jsonify(error="Not allowed"), 403
    d = request.get_json(silent=True) or {}
    status, note = d.get("status"), str(d.get("note", "")).strip()[:500]
    if status not in STATUSES:
        return jsonify(error="Invalid status"), 400
    if status == "declined" and len(note) < 5:     # a person must give a reason; the AI never declines anyone
        return jsonify(error="Please give a short reason when declining a candidate"), 400
    a.status, a.note = status, note or None
    db.session.commit()
    return jsonify(ok=True)


@bp.route("/api/employer/company", methods=["GET", "PUT"])
@auth("employer")
def company():
    if request.method == "PUT":
        d = request.get_json(silent=True) or {}
        g.user.company = {k: str(d.get(k, ""))[:1000] for k in ("name", "description", "website", "location")}
        db.session.commit()
    return jsonify(company=g.user.company or {}, verified=g.user.verified)


@bp.post("/api/employer/ai/improve")
@auth("employer")
def improve():
    d = request.get_json(silent=True) or {}
    text = str(d.get("description", "")).strip()[:4000]
    if len(text) < 10:
        return jsonify(error="Write a short description first"), 400
    a = llm("Rewrite this job description in clear, inclusive language with short sentences. Keep every requirement exactly as given, do not add requirements, "
            "and remove wording that excludes people (for example 'must be able-bodied'). Skills: " + ", ".join(map(str, d.get("skills", [])))[:500] + "\n\n" + text, SYS)
    if a is None:
        return jsonify(error="INUA AI is temporarily unavailable. You can still edit the description yourself."), 503
    return jsonify(text=a, note="Draft only. Review before publishing.")
