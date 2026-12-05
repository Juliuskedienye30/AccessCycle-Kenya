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
bp = Blueprint("business", __name__)

@bp.route("/api/business/plan",methods=["GET","PUT"])
@auth()
def business():
    if request.method=="PUT":
        d=request.get_json(silent=True) or {}
        try: g.user.biz={**(g.user.biz or {}),**{k:str(d[k])[:500] for k in ("what","who","where","cost","price","marketing") if k in d}}; plan(g.user.biz); db.session.commit()
        except ValueError: return jsonify(error="Cost and price must be numbers"),400
    return jsonify(plan(g.user.biz or {}))
