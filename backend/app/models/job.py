from datetime import datetime

from sqlalchemy import false

from ..extensions import db


class Job(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200))
    employer = db.Column(db.String(200))
    location = db.Column(db.String(120))
    mode = db.Column(db.String(20))                      # remote | hybrid | on-site | gig | internship
    skills = db.Column(db.JSON)
    description = db.Column(db.Text)
    requirements = db.Column(db.Text)
    experience_level = db.Column(db.String(30))          # entry | intermediate | senior
    category = db.Column(db.String(40))
    deadline = db.Column(db.String(20))
    approved = db.Column(db.Boolean, default=False)
    closed = db.Column(db.Boolean, nullable=False, default=False, server_default=false())
    owner_id = db.Column(db.Integer, nullable=True)
    source_type = db.Column(db.String(30), nullable=False, default="employer", server_default="employer")
    source_name = db.Column(db.String(120))
    external_id = db.Column(db.String(200))
    source_url = db.Column(db.String(500))
    accessibility_details = db.Column(db.Text)
    accessibility_evidence = db.Column(db.Text)
    accessibility_verified = db.Column(db.Boolean, nullable=False, default=False, server_default=false())


class Application(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"))
    job_id = db.Column(db.Integer, db.ForeignKey("job.id"))
    status = db.Column(db.String(20), default="submitted")   # submitted | shortlisted | declined | hired
    note = db.Column(db.Text)                                 # reason, required when an employer declines
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
