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
bp = Blueprint("career", __name__)

@bp.route("/api/career/cv", methods=["GET", "PUT"])
@auth()
def cv():
    if request.method == "PUT":
        d = request.get_json(silent=True) or {}
        keys = ("name", "role", "experience", "education", "projects", "certifications")
        g.user.cv = {**(g.user.cv or {}), **{k: str(d[k])[:2000] for k in keys if k in d}}
        db.session.commit()
    return jsonify(build_cv(g.user))


@bp.post("/api/career/cv/summary")
@auth()
def cv_summary():
    d = g.user.cv or {}
    if not (d.get("role") and (d.get("experience") or g.user.skills)):
        return jsonify(error="Add your target role and some experience or skills first"), 400
    a = llm("Write a 3 sentence professional summary using ONLY these facts, add nothing else: " + json.dumps({"role": d.get("role"), "experience": d.get("experience"), "skills": g.user.skills}), SYS)
    if a is None:
        return jsonify(error="INUA AI is temporarily unavailable. Write your own summary or try again later."), 503
    return jsonify(summary=a, note="Draft only. Review and edit before using.")


@bp.get("/api/career/interview/questions")
@auth()
def interview_questions():
    jid = request.args.get("job_id", type=int)
    j = Job.query.filter_by(id=jid, approved=True).first() if jid else None
    return jsonify(job=j.title if j else None, questions=questions_for(j))


@bp.post("/api/career/interview/evaluate")
@auth()
def interview():
    t = str((request.get_json(silent=True) or {}).get("answer", "")).strip()
    if len(t.split()) < 3:
        return jsonify(error="Answer is empty"), 400
    r = eval_answer(t)
    a = llm("Interview answer: " + t + "\nGive one strength and one improvement in 2 sentences. Do not invent facts about the candidate.", "You are a kind interview coach. Use simple language.")
    if a:
        r["ai_feedback"] = a
    return jsonify(r)
