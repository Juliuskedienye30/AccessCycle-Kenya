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
bp = Blueprint("learning", __name__)

@bp.get("/api/learning/courses")
@auth()
def courses():
    done = done_ids(g.user)
    return jsonify(courses=[{"id": c.id, "title": c.title, "grants": c.grants, "lessons": [{"id": l.id, "title": l.title, "done": l.id in done} for l in c.lessons],
                             "modules": len(c.modules), "available_modules": sum(m.available for m in c.modules)} for c in Course.query.all()])


@bp.get("/api/learning/plan")
@auth()
def plan():
    """Turn a goal such as 'I know nothing about digital marketing' into an ordered path using real lessons and progress."""
    goal = request.args.get("goal", "")[:300]
    g.user.ctx = {**(g.user.ctx or {}), "learning_goal": goal}
    db.session.commit()
    return jsonify(plan_for_goal(g.user, goal))


@bp.get("/api/learning/lessons/<int:lid>")
@auth()
def lesson(lid):
    l = db.get_or_404(Lesson, lid)
    simple = (g.user.prefs or {}).get("simple_language")
    return jsonify(id=l.id, course_id=l.course_id, title=l.title, body=l.simple if simple else l.body, question=l.question, options=l.options)


@bp.post("/api/learning/lessons/<int:lid>/answer")
@auth()
def answer(lid):
    l = db.get_or_404(Lesson, lid)
    a = (request.get_json(silent=True) or {}).get("answer")
    if not isinstance(a, int) or not 0 <= a < len(l.options):
        return jsonify(error="Choose one of the options"), 400
    if a != l.answer:
        return jsonify(correct=False, explain=l.explain, next="Re-read the lesson, then try again.")
    if not Progress.query.filter_by(user_id=g.user.id, lesson_id=lid).first():
        db.session.add(Progress(user_id=g.user.id, lesson_id=lid))
        db.session.commit()
    c = l.course
    done = done_ids(g.user)
    full = all(x.id in done for x in c.lessons)
    added = []
    if full:
        added = [s for s in c.grants if s not in g.user.skills]
        g.user.skills = list(g.user.skills) + added
        db.session.commit()
    nxt = next((x.id for x in c.lessons if x.id not in done), None)
    return jsonify(correct=True, explain=l.explain, course_complete=full, skills_added=added, next_lesson_id=nxt)
