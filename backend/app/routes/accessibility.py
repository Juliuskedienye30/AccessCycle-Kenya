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
bp = Blueprint("accessibility", __name__)

@bp.get("/api/accessibility")
@auth()
def get_prefs():
    return jsonify(prefs=g.user.prefs or {})


@bp.put("/api/accessibility")
@auth()
def put_prefs():
    """Store how the user wants INUA to work. The frontend, the AI agent and the image analysis all read these."""
    clean, error = clean_prefs(request.get_json(silent=True) or {})
    if error:
        return jsonify(error=error), 400
    g.user.prefs = {**(g.user.prefs or {}), **clean}
    db.session.commit()
    return jsonify(prefs=g.user.prefs)
