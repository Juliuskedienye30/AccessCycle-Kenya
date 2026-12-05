from datetime import datetime

from ..extensions import db


class Report(db.Model):
    """A user's report of a job for moderators to review."""
    id = db.Column(db.Integer, primary_key=True)
    reporter_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=True)
    job_id = db.Column(db.Integer, db.ForeignKey("job.id"))
    reason = db.Column(db.Text)
    status = db.Column(db.String(20), default="open")        # open | resolved
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
