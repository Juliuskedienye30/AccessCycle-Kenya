"""Registration, login, logout everywhere, password change and password reset."""
import os
import re

from flask import Blueprint, current_app, g, jsonify, request
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer
from werkzeug.security import check_password_hash, generate_password_hash

from ..extensions import db
from ..mailer import send_mail
from ..models import User
from ..ratelimit import client_ip, hit
from ..security import auth, issue_token

bp = Blueprint("auth", __name__)
EMAIL = re.compile(r"[^@\s]+@[^@\s]+\.\w+$")
DUMMY_HASH = generate_password_hash("not-a-real-password")  # equalises timing for unknown emails


def too_many(retry):
    resp = jsonify(error="Too many attempts. Please wait a few minutes and try again.")
    resp.status_code = 429
    resp.headers["Retry-After"] = str(retry)
    return resp


def password_problem(password, email=""):
    if len(password) < 10:
        return "Use at least 10 characters"
    if password.isdigit():
        return "Choose a password that is not only numbers"
    name = email.split("@")[0].lower()
    if len(name) >= 4 and name in password.lower():
        return "Password must not contain your email name"
    return None


def reset_serializer():
    return URLSafeTimedSerializer(current_app.config["SECRET_KEY"], salt="inua-reset")


@bp.post("/api/auth/register")
def register():
    ok, retry = hit("register:" + client_ip(), 20, 3600)
    if not ok:
        return too_many(retry)
    data = request.get_json(silent=True) or {}
    email, password = str(data.get("email", "")).strip().lower(), str(data.get("password", ""))
    if not EMAIL.match(email):
        return jsonify(error="Enter a valid email address"), 400
    problem = password_problem(password, email)
    if problem:
        return jsonify(error=problem), 400
    role = data.get("role", "individual")
    if role not in ("individual", "employer"):
        return jsonify(error="Invalid role"), 400
    if User.query.filter_by(email=email).first():
        return jsonify(error="Email already registered"), 409
    user = User(email=email, pw=generate_password_hash(password), name=str(data.get("name", ""))[:120], role=role, skills=[], prefs={}, cv={}, biz={}, ctx={})
    db.session.add(user)
    db.session.commit()
    return jsonify(token=issue_token(user), role=user.role), 201


@bp.post("/api/auth/login")
def login():
    data = request.get_json(silent=True) or {}
    email = str(data.get("email", "")).strip().lower()
    for key, limit in (("login-ip:" + client_ip(), 30), ("login-email:" + email, 8)):
        ok, retry = hit(key, limit, 900)
        if not ok:
            return too_many(retry)
    user = User.query.filter_by(email=email).first()
    valid = check_password_hash(user.pw if user else DUMMY_HASH, str(data.get("password", "")))
    if not (user and valid):
        return jsonify(error="Wrong email or password"), 401
    if not user.active:
        return jsonify(error="This account is suspended. Please contact support."), 403
    return jsonify(token=issue_token(user), role=user.role)


@bp.post("/api/auth/logout-all")
@auth()
def logout_all():
    """Revoke every token issued for this account (all devices)."""
    g.user.token_version += 1
    db.session.commit()
    return jsonify(ok=True)


@bp.post("/api/auth/change-password")
@auth()
def change_password():
    data = request.get_json(silent=True) or {}
    if not check_password_hash(g.user.pw, str(data.get("current_password", ""))):
        return jsonify(error="Current password is wrong"), 400
    new = str(data.get("new_password", ""))
    problem = password_problem(new, g.user.email)
    if problem:
        return jsonify(error=problem), 400
    g.user.pw = generate_password_hash(new)
    g.user.token_version += 1
    db.session.commit()
    return jsonify(token=issue_token(g.user))


@bp.post("/api/auth/forgot")
def forgot():
    """Always answers the same way so the endpoint cannot be used to discover which emails have accounts."""
    email = str((request.get_json(silent=True) or {}).get("email", "")).strip().lower()
    ok, retry = hit("forgot-ip:" + client_ip(), 5, 3600)
    if not ok:
        return too_many(retry)
    user = User.query.filter_by(email=email).first()
    if user and hit("forgot-email:" + email, 3, 3600)[0]:
        token = reset_serializer().dumps({"id": user.id, "f": user.pw[-16:]})
        link = os.getenv("FRONTEND_URL", "http://localhost:5173").rstrip("/") + "/reset?token=" + token
        send_mail(user.email, "Reset your INUA password", f"Open this link within one hour to choose a new password:\n{link}\n\nIf you did not ask for this, ignore this email.")
    return jsonify(message="If that email has an account, we sent a reset link."), 202


@bp.post("/api/auth/reset")
def reset():
    data = request.get_json(silent=True) or {}
    try:
        payload = reset_serializer().loads(str(data.get("token", "")), max_age=3600)
        user = db.session.get(User, payload["id"])
        if not user or user.pw[-16:] != payload["f"]:  # the link stops working once the password changed
            raise BadSignature("used")
    except (BadSignature, SignatureExpired, KeyError, TypeError):
        return jsonify(error="This reset link is invalid or has expired"), 400
    new = str(data.get("new_password", ""))
    problem = password_problem(new, user.email)
    if problem:
        return jsonify(error=problem), 400
    user.pw = generate_password_hash(new)
    user.token_version += 1
    db.session.commit()
    return jsonify(ok=True)
