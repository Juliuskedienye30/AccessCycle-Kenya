from datetime import datetime
from ..extensions import db

class Interaction(db.Model):                          # aggregate-safe: intent only, no message text
    id = db.Column(db.Integer, primary_key=True); user_id = db.Column(db.Integer); intent = db.Column(db.String(40)); used_llm = db.Column(db.Boolean)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
