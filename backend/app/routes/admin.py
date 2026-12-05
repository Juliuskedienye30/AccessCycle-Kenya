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
bp = Blueprint("admin", __name__)

def _lesson_values(d):
    title, body, question = (str(d.get(k, "")).strip() for k in ("title", "body", "question"))
    options, answer = d.get("options"), d.get("answer")
    if not (title and body and question) or not isinstance(options, list) or not 2 <= len(options) <= 5 or not all(isinstance(o, str) and o.strip() for o in options):
        return None, "A lesson needs a title, text, a question and 2 to 5 options"
    if not isinstance(answer, int) or not 0 <= answer < len(options):
        return None, "answer must be the position of the correct option"
    return dict(title=title[:160], body=body, simple=str(d.get("simple") or body)[:2000], question=question[:200], options=[o.strip() for o in options], answer=answer, explain=str(d.get("explain", ""))[:500]), None


@bp.get("/api/admin/users")
@auth("admin")
def admin_users():
    return jsonify(users=[{"id": u.id, "email": u.email, "role": u.role, "active": u.active, "created": u.created_at.date().isoformat() if u.created_at else None} for u in User.query.order_by(User.id)])


@bp.post("/api/admin/users/<int:uid>/active")
@auth("admin")
def set_active(uid):
    u = db.get_or_404(User, uid)
    if u.id == g.user.id:
        return jsonify(error="You cannot suspend your own account"), 400
    u.active = bool((request.get_json(silent=True) or {}).get("active"))
    u.token_version += 1                   # signs the user out everywhere immediately
    db.session.commit()
    return jsonify(ok=True)


@bp.get("/api/admin/employers")
@auth("admin")
def admin_employers():
    return jsonify(employers=[{"id": u.id, "email": u.email, "company": (u.company or {}).get("name") or u.name, "verified": u.verified, "jobs": Job.query.filter_by(owner_id=u.id).count()} for u in User.query.filter_by(role="employer")])


@bp.post("/api/admin/employers/<int:uid>/verify")
@auth("admin")
def verify_employer(uid):
    u = db.get_or_404(User, uid)
    if u.role != "employer":
        return jsonify(error="Not an employer"), 400
    u.verified = bool((request.get_json(silent=True) or {}).get("verified"))
    db.session.commit()
    return jsonify(ok=True)


@bp.get("/api/admin/jobs")
@auth("admin")
def admin_jobs():
    return jsonify(jobs=[{"id": j.id, "title": j.title, "employer": j.employer, "approved": j.approved, "closed": j.closed,
                          "source_type": j.source_type, "source_name": j.source_name, "source_url": j.source_url,
                          "accessibility_details": j.accessibility_details or "", "accessibility_verified": j.accessibility_verified,
                          "reports": Report.query.filter_by(job_id=j.id, status="open").count()} for j in Job.query.order_by(Job.approved, Job.id)])


@bp.post("/api/admin/jobs/<int:jid>/approve")
@auth("admin")
def approve(jid):
    db.get_or_404(Job, jid).approved = True
    db.session.commit()
    return jsonify(ok=True)


@bp.post("/api/admin/jobs/<int:jid>/unpublish")
@auth("admin")
def unpublish(jid):
    db.get_or_404(Job, jid).approved = False
    db.session.commit()
    return jsonify(ok=True)


@bp.post("/api/admin/jobs/<int:jid>/accessibility")
@auth("admin")
def verify_job_accessibility(jid):
    job = db.get_or_404(Job, jid)
    data = request.get_json(silent=True) or {}
    verified = data.get("verified")
    evidence = data.get("evidence", "")
    if not isinstance(verified, bool):
        return jsonify(error="verified must be true or false"), 400
    if not isinstance(evidence, str):
        return jsonify(error="evidence must be text"), 400
    evidence = evidence.strip()[:2000]
    if verified and (not job.accessibility_details or len(evidence) < 10):
        return jsonify(error="Add reported accessibility details and a verification note of at least 10 characters"), 400
    job.accessibility_verified = verified
    job.accessibility_evidence = evidence if verified else None
    db.session.commit()
    return jsonify(ok=True)


@bp.get("/api/admin/learning")
@auth("admin")
def admin_learning():
    return jsonify(courses=[{"id": c.id, "title": c.title, "grants": c.grants, "lessons": [{"id": l.id, "title": l.title, "body": l.body, "simple": l.simple, "question": l.question, "options": l.options, "answer": l.answer, "explain": l.explain} for l in c.lessons]} for c in Course.query.all()])


@bp.post("/api/admin/courses/<int:cid>/lessons")
@auth("admin")
def add_lesson(cid):
    c = db.get_or_404(Course, cid)
    values, error = _lesson_values(request.get_json(silent=True) or {})
    if error:
        return jsonify(error=error), 400
    l = Lesson(course_id=c.id, position=len(c.lessons), **values)
    db.session.add(l)
    db.session.commit()
    return jsonify(id=l.id), 201


@bp.put("/api/admin/lessons/<int:lid>")
@auth("admin")
def edit_lesson(lid):
    l = db.get_or_404(Lesson, lid)
    values, error = _lesson_values(request.get_json(silent=True) or {})
    if error:
        return jsonify(error=error), 400
    for k, v in values.items():
        setattr(l, k, v)
    db.session.commit()
    return jsonify(ok=True)


@bp.delete("/api/admin/lessons/<int:lid>")
@auth("admin")
def delete_lesson(lid):
    l = db.get_or_404(Lesson, lid)
    Progress.query.filter_by(lesson_id=lid).delete()
    db.session.delete(l)
    db.session.commit()
    return jsonify(ok=True)


@bp.get("/api/admin/reports")
@auth("admin")
def admin_reports():
    rows = Report.query.filter_by(status=request.args.get("status", "open")).order_by(Report.id.desc())
    return jsonify(reports=[{"id": r.id, "job_id": r.job_id, "job": getattr(db.session.get(Job, r.job_id), "title", "(removed)"), "reason": r.reason, "status": r.status} for r in rows])


@bp.post("/api/admin/reports/<int:rid>/resolve")
@auth("admin")
def resolve_report(rid):
    r = db.get_or_404(Report, rid)
    action = (request.get_json(silent=True) or {}).get("action")
    if action not in ("unpublish", "dismiss"):
        return jsonify(error="action must be unpublish or dismiss"), 400
    if action == "unpublish":
        job = db.session.get(Job, r.job_id)
        if job:
            job.approved = False
    r.status = "resolved"
    db.session.commit()
    return jsonify(ok=True)


@bp.get("/api/admin/ai")
@auth("admin")
def admin_ai():
    """Aggregate counts only. Message text is never stored, so it cannot be shown here."""
    from datetime import datetime, timedelta
    from sqlalchemy import func
    since = datetime.utcnow() - timedelta(hours=24)
    return jsonify(by_intent=dict(db.session.query(Interaction.intent, func.count()).group_by(Interaction.intent).all()),
                   ai_calls_24h=Interaction.query.filter(Interaction.used_llm.is_(True), Interaction.created_at >= since).count())


@bp.get("/api/admin/stats")
@auth("admin")
def admin_stats():
    from sqlalchemy import func
    return jsonify(users=dict(db.session.query(User.role, func.count()).group_by(User.role).all()), jobs=Job.query.count(), published=Job.query.filter_by(approved=True, closed=False).count(),
                   applications=Application.query.count(), lessons_completed=Progress.query.count(), open_reports=Report.query.filter_by(status="open").count())
