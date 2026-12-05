"""Deep course content: Course -> Module -> Topic (notes + exercises), module exams, progress and exam attempts."""
from datetime import datetime

from sqlalchemy import false

from ..extensions import db


class Module(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey("course.id"), index=True)
    position = db.Column(db.Integer, default=0)
    title = db.Column(db.String(160))
    summary = db.Column(db.Text)
    pass_mark = db.Column(db.Integer, default=70)              # percent needed to pass the module exam
    exam = db.Column(db.JSON, default=list)                     # [{q, options, answer, explain}]
    available = db.Column(db.Boolean, nullable=False, default=False, server_default=false())   # true only when every topic has notes and the exam is written
    course = db.relationship("Course", backref=db.backref("modules", order_by="Module.position"))
    topics = db.relationship("Topic", backref="module", order_by="Topic.position", cascade="all, delete-orphan")


class Topic(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    module_id = db.Column(db.Integer, db.ForeignKey("module.id"), index=True)
    position = db.Column(db.Integer, default=0)
    title = db.Column(db.String(200))
    notes = db.Column(db.Text)                                  # Markdown; empty while the topic is only outlined
    exercises = db.Column(db.JSON, default=list)                # choice questions and practice tasks


class TopicProgress(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), index=True)
    topic_id = db.Column(db.Integer, db.ForeignKey("topic.id"))
    checks = db.Column(db.JSON, default=dict)                   # {"0": true, ...} exercises done correctly or attempted
    completed = db.Column(db.Boolean, nullable=False, default=False, server_default=false())


class ExamAttempt(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), index=True)
    module_id = db.Column(db.Integer, db.ForeignKey("module.id"))
    score = db.Column(db.Integer)
    passed = db.Column(db.Boolean)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
