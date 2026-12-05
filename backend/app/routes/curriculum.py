"""Deep curriculum: modules, topics with notes and exercises, module exams graded on the server, and the content loader."""
import json
import os

from flask import Blueprint, current_app, g, jsonify, request
from itsdangerous import BadSignature, URLSafeSerializer

from ..extensions import db
from ..models import Course, ExamAttempt, Module, Topic, TopicProgress, User
from ..ratelimit import client_ip, hit
from ..security import auth

bp = Blueprint("curriculum", __name__)


# ---------------------------------------------------------------- content loader
def load_content(directory):
    """Load course JSON files into the database. Safe to run again: modules and topics are matched by position,
    so ids (and therefore every learner's progress) are kept. Returns a short report."""
    report = []
    for name in sorted(os.listdir(directory)):
        if not name.endswith(".json"):
            continue
        data = json.load(open(os.path.join(directory, name), encoding="utf-8"))
        course = Course.query.filter_by(title=data["course"]).first()
        if not course:
            course = Course(title=data["course"], grants=data.get("grants", []))
            db.session.add(course)
            db.session.flush()
        existing = {m.position: m for m in Module.query.filter_by(course_id=course.id)}
        for mpos, mdata in enumerate(data["modules"]):
            module = existing.pop(mpos, None) or Module(course_id=course.id, position=mpos)
            topics = mdata["topics"]
            module.title, module.summary, module.pass_mark = mdata["title"], mdata.get("summary", ""), mdata.get("pass_mark", 70)
            module.exam = mdata.get("exam", [])
            module.available = bool(module.exam) and all(t.get("notes") for t in topics)
            db.session.add(module)
            db.session.flush()
            old_topics = {t.position: t for t in module.topics}
            for tpos, tdata in enumerate(topics):
                topic = old_topics.pop(tpos, None) or Topic(module_id=module.id, position=tpos)
                topic.title, topic.notes, topic.exercises = tdata["title"], tdata.get("notes", ""), tdata.get("exercises", [])
                db.session.add(topic)
            for stale in old_topics.values():
                TopicProgress.query.filter_by(topic_id=stale.id).delete()
                db.session.delete(stale)
        for stale in existing.values():
            db.session.delete(stale)
        db.session.commit()
        report.append(f"{data['course']}: {len(data['modules'])} modules")
    return report


# ---------------------------------------------------------------- helpers
def _progress(user, topic_id):
    return TopicProgress.query.filter_by(user_id=user.id, topic_id=topic_id).first()


def _done_topics(user, module):
    ids = {p.topic_id for p in TopicProgress.query.filter_by(user_id=user.id, completed=True)}
    return [t for t in module.topics if t.id in ids]


def _best(user, module):
    attempts = ExamAttempt.query.filter_by(user_id=user.id, module_id=module.id).all()
    return (max(a.score for a in attempts) if attempts else None), any(a.passed for a in attempts)


def _module_summary(user, module):
    best, passed = _best(user, module)
    return {"id": module.id, "position": module.position + 1, "title": module.title, "summary": module.summary, "available": module.available,
            "topics": [{"id": t.id, "title": t.title, "done": t in _done_topics(user, module)} for t in module.topics],
            "topic_count": len(module.topics), "topics_done": len(_done_topics(user, module)), "exam_questions": len(module.exam or []),
            "pass_mark": module.pass_mark, "best_score": best, "passed": passed}


def _exercise_public(ex):
    """What the learner may see before answering: never the correct option or the model answer."""
    if ex["type"] == "choice":
        return {"type": "choice", "q": ex["q"], "options": ex["options"]}
    return {"type": "practice", "task": ex["task"]}


# ---------------------------------------------------------------- routes
@bp.get("/api/curriculum/courses")
@auth()
def courses():
    out = []
    for c in Course.query.all():
        mods = [_module_summary(g.user, m) for m in c.modules]
        out.append({"id": c.id, "title": c.title, "grants": c.grants, "modules": len(mods), "available_modules": sum(m["available"] for m in mods),
                    "passed_modules": sum(bool(m["passed"]) for m in mods)})
    return jsonify(courses=out)


@bp.get("/api/curriculum/courses/<int:cid>")
@auth()
def course(cid):
    c = db.get_or_404(Course, cid)
    return jsonify(id=c.id, title=c.title, grants=c.grants, modules=[_module_summary(g.user, m) for m in c.modules])


@bp.get("/api/curriculum/topics/<int:tid>")
@auth()
def topic(tid):
    t = db.get_or_404(Topic, tid)
    if not t.module.available:
        return jsonify(error="These notes are still being written."), 404
    p = _progress(g.user, t.id)
    topics = t.module.topics
    i = topics.index(t)
    g.user.ctx = {**(g.user.ctx or {}), "topic_id": t.id}
    db.session.commit()
    return jsonify(id=t.id, title=t.title, notes=t.notes, module={"id": t.module.id, "title": t.module.title, "position": t.module.position + 1},
                   course_id=t.module.course_id, exercises=[_exercise_public(e) for e in t.exercises], checks=(p.checks if p else {}), completed=bool(p and p.completed),
                   prev_id=topics[i - 1].id if i else None, next_id=topics[i + 1].id if i + 1 < len(topics) else None,
                   exam_ready=False)


def _row(user, topic):
    p = _progress(user, topic.id)
    if not p:
        p = TopicProgress(user_id=user.id, topic_id=topic.id, checks={}, completed=False)
        db.session.add(p)
    return p


@bp.post("/api/curriculum/topics/<int:tid>/check")
@auth()
def check(tid):
    """Check a multiple-choice exercise. The answer is judged here, so it cannot be read from the page."""
    t = db.get_or_404(Topic, tid)
    d = request.get_json(silent=True) or {}
    i, a = d.get("index"), d.get("answer")
    if not isinstance(i, int) or not 0 <= i < len(t.exercises) or t.exercises[i]["type"] != "choice" or not isinstance(a, int):
        return jsonify(error="Invalid exercise"), 400
    ex = t.exercises[i]
    correct = a == ex["answer"]
    if correct:
        p = _row(g.user, t)
        p.checks = {**(p.checks or {}), str(i): True}
        db.session.commit()
    return jsonify(correct=correct, explain=ex["explain"])


@bp.post("/api/curriculum/topics/<int:tid>/practice")
@auth()
def practice(tid):
    """A practice task counts once the learner writes an honest attempt; the model answer is then shown for self-checking."""
    t = db.get_or_404(Topic, tid)
    d = request.get_json(silent=True) or {}
    i, text = d.get("index"), str(d.get("response", "")).strip()
    if not isinstance(i, int) or not 0 <= i < len(t.exercises) or t.exercises[i]["type"] != "practice":
        return jsonify(error="Invalid exercise"), 400
    if len(text) < 10:
        return jsonify(error="Write your own answer first (at least a sentence). Then you can compare it with the model answer."), 400
    p = _row(g.user, t)
    p.checks = {**(p.checks or {}), str(i): True}
    db.session.commit()
    return jsonify(model_answer=t.exercises[i]["model_answer"])


@bp.post("/api/curriculum/topics/<int:tid>/complete")
@auth()
def complete(tid):
    t = db.get_or_404(Topic, tid)
    p = _row(g.user, t)
    missing = [i for i in range(len(t.exercises)) if not (p.checks or {}).get(str(i))]
    if missing:
        return jsonify(error="Finish the exercises first", missing=missing), 400
    p.completed = True
    db.session.commit()
    return jsonify(ok=True, topics_done=len(_done_topics(g.user, t.module)), topic_count=len(t.module.topics))


@bp.get("/api/curriculum/modules/<int:mid>/exam")
@auth()
def exam(mid):
    m = db.get_or_404(Module, mid)
    if not m.available:
        return jsonify(error="This module is still being written."), 404
    if len(_done_topics(g.user, m)) < len(m.topics):
        return jsonify(error="Finish every topic in this module before the exam."), 403
    best, passed = _best(g.user, m)
    return jsonify(module=m.title, pass_mark=m.pass_mark, best_score=best, passed=passed,
                   questions=[{"q": q["q"], "options": q["options"]} for q in m.exam])


@bp.post("/api/curriculum/modules/<int:mid>/exam")
@auth()
def submit_exam(mid):
    m = db.get_or_404(Module, mid)
    if not m.available:
        return jsonify(error="This module is still being written."), 404
    if len(_done_topics(g.user, m)) < len(m.topics):
        return jsonify(error="Finish every topic in this module before the exam."), 403
    ok, _ = hit(f"exam:{g.user.id}", 20, 86400)
    if not ok:
        return jsonify(error="Too many exam attempts today. Revise the notes and try again tomorrow."), 429
    answers = (request.get_json(silent=True) or {}).get("answers")
    if not isinstance(answers, list) or len(answers) != len(m.exam) or not all(isinstance(a, int) for a in answers):
        return jsonify(error="Answer every question"), 400
    results = [{"correct": a == q["answer"], "correct_option": q["answer"], "explain": q["explain"]} for a, q in zip(answers, m.exam)]
    score = round(100 * sum(r["correct"] for r in results) / len(results))
    passed = score >= m.pass_mark
    db.session.add(ExamAttempt(user_id=g.user.id, module_id=m.id, score=score, passed=passed))
    db.session.commit()
    course_done, added = False, []
    if passed:
        modules = m.course.modules
        course_done = all(x.available and _best(g.user, x)[1] for x in modules)
        if course_done:                                  # every module written and passed: the course skills are earned
            added = [s for s in m.course.grants if s not in g.user.skills]
            g.user.skills = list(g.user.skills) + added
            db.session.commit()
    return jsonify(score=score, passed=passed, pass_mark=m.pass_mark, results=results, course_complete=course_done, skills_added=added)


# ---------------------------------------------------------------- certificates
def _certificate_serializer():
    return URLSafeSerializer(current_app.config["SECRET_KEY"], salt="inua-certificate")


@bp.get("/api/curriculum/modules/<int:mid>/certificate")
@auth()
def certificate(mid):
    """A certificate exists only for a passed module exam. The code lets anyone check it without logging in."""
    m = db.get_or_404(Module, mid)
    best = ExamAttempt.query.filter_by(user_id=g.user.id, module_id=mid, passed=True).order_by(ExamAttempt.score.desc(), ExamAttempt.id).first()
    if not best:
        return jsonify(error="Pass the module exam to get a certificate."), 403
    code = _certificate_serializer().dumps({"u": g.user.id, "m": mid, "s": best.score})
    return jsonify(name=g.user.name or "", module=m.title, module_number=m.position + 1, course=m.course.title, score=best.score, date=best.created_at.date().isoformat(), code=code)


@bp.get("/api/certificates/<code>")
def verify_certificate(code):
    """Public check of a certificate code. Reveals only what is printed on the certificate."""
    ok, _ = hit("verify:" + client_ip(), 60, 3600)
    if not ok:
        return jsonify(error="Too many checks. Try again later."), 429
    try:
        data = _certificate_serializer().loads(code)
        attempt = ExamAttempt.query.filter_by(user_id=data["u"], module_id=data["m"], passed=True, score=data["s"]).first()
        user, module = db.session.get(User, data["u"]), db.session.get(Module, data["m"])
    except (BadSignature, KeyError, TypeError):
        return jsonify(valid=False), 404
    if not (attempt and user and module):         # also invalid once the learner has deleted their account
        return jsonify(valid=False), 404
    return jsonify(valid=True, name=user.name or "Learner", module=module.title, course=module.course.title, score=data["s"], date=attempt.created_at.date().isoformat())
