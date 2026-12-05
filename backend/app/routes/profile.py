import re, os, json
from flask import Blueprint, request, jsonify, g
from werkzeug.security import generate_password_hash, check_password_hash
from ..extensions import db
from ..models import *
from ..security import auth, serializer
from ..services.matching import match, course_for, done_ids, job_dict, search_jobs
from ..services.cv import build_cv
from ..services.interview import eval_answer
from ..services.business import plan
from ..ai.provider import llm, vision, KW
from ..ai.prompts import SYS
bp = Blueprint("profile", __name__)

@bp.route("/api/profile",methods=["GET","PUT"])
@auth()
def profile():
    u=g.user
    if request.method=="PUT":
        d=request.get_json(silent=True) or {}
        if isinstance(d.get("name"), str): u.name = d["name"].strip()[:120]
        if "skills" in d and isinstance(d["skills"],list): u.skills=[str(s)[:60] for s in d["skills"]][:50]
        if "prefs" in d and isinstance(d["prefs"],dict): u.prefs={k:d["prefs"][k] for k in ("language","output_mode","simple_language","large_text","high_contrast","reduce_typing","step_by_step","sign_language") if k in d["prefs"]}
        db.session.commit()
    return jsonify(email=u.email,name=u.name,role=u.role,skills=u.skills,prefs=u.prefs,ctx=u.ctx)


@bp.delete("/api/profile")
@auth()
def delete_account():
    """Permanently delete the account and personal data. Usage records are kept anonymised for aggregate statistics."""
    data = request.get_json(silent=True) or {}
    if not check_password_hash(g.user.pw, str(data.get("password", ""))):
        return jsonify(error="Password is wrong"), 400
    if g.user.role == "admin":
        return jsonify(error="Ask another administrator to remove an administrator account"), 400
    uid = g.user.id
    Progress.query.filter_by(user_id=uid).delete()
    TopicProgress.query.filter_by(user_id=uid).delete()
    ExamAttempt.query.filter_by(user_id=uid).delete()
    Application.query.filter_by(user_id=uid).delete()
    Interaction.query.filter_by(user_id=uid).update({"user_id": None})
    Job.query.filter_by(owner_id=uid).update({"owner_id": None, "approved": False})
    Report.query.filter_by(reporter_id=uid).update({"reporter_id": None})
    db.session.delete(g.user)
    db.session.commit()
    return jsonify(ok=True)
