from datetime import datetime

from sqlalchemy import false, true

from ..extensions import db


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(200), unique=True, nullable=False)
    pw = db.Column(db.String(300), nullable=False)
    name = db.Column(db.String(120), default="")
    profile_image = db.Column(db.Text)
    role = db.Column(db.String(20), default="individual")        # individual | employer | admin
    skills = db.Column(db.JSON, default=list)
    prefs = db.Column(db.JSON, default=dict)                      # accessibility / interaction preferences
    cv = db.Column(db.JSON, default=dict)
    biz = db.Column(db.JSON, default=dict)
    ctx = db.Column(db.JSON, default=dict)                        # current goal / job, so the user need not repeat themselves
    company = db.Column(db.JSON, default=dict)                    # employer profile
    token_version = db.Column(db.Integer, default=0, nullable=False)   # bump to revoke every issued token
    active = db.Column(db.Boolean, nullable=False, default=True, server_default=true())
    verified = db.Column(db.Boolean, nullable=False, default=False, server_default=false())  # verified employers publish without review
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
