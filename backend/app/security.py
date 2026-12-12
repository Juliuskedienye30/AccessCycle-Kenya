"""Authentication and authorisation. Roles are enforced here on the server, never by hiding UI."""
from functools import wraps

from flask import current_app, g, jsonify, request
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

from .extensions import db
from .models import User



def serializer():
    return URLSafeTimedSerializer(current_app.config["SECRET_KEY"])



def issue_token(user):
    """Signed token carrying the user id and token_version. Bumping token_version revokes every token."""
    return serializer().dumps({"id": user.id, "v": user.token_version})

def auth(*roles):
    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            token = request.headers.get("Authorization", "").replace("Bearer ", "")
            try:
                data = serializer().loads(token, max_age=current_app.config["TOKEN_TTL_SECONDS"])
                user = db.session.get(User, data["id"])
                valid = bool(user) and user.active and user.token_version == data["v"]
            except (BadSignature, SignatureExpired, KeyError, TypeError):
                valid = False
            if not valid:
                return jsonify(error="Sign in required"), 401
            g.user = user
            if roles and user.role not in roles:
                return jsonify(error="Not allowed"), 403
            return view(*args, **kwargs)
        return wrapper
    return decorator
