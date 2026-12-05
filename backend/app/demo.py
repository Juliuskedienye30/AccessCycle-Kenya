"""Demo accounts for competitions and training. Never run this on a real production system without --force."""
from .extensions import db
from .models import Application, ExamAttempt, Job, Module, Topic, TopicProgress, User
from werkzeug.security import generate_password_hash

DEMO_PASSWORD = "demo-inua-2026"
ACCOUNTS = {"learner": "learner@demo.inua", "employer": "employer@demo.inua", "admin": "admin@demo.inua"}


def seed_demo():
    """Create a learner with progress, a verified employer with jobs and a shortlisted application, and an admin. Returns a list of lines to print."""
    if User.query.filter_by(email=ACCOUNTS["learner"]).first():
        return ["Demo accounts already exist."]
    pw = generate_password_hash(DEMO_PASSWORD)
    learner = User(email=ACCOUNTS["learner"], pw=pw, name="Amina Wanjiku", role="individual", skills=["Communication", "Customer service", "Computer basics"],
                   prefs={"onboarded": True, "simple_language": True, "audio_enabled": True, "output_mode": "audio", "step_by_step": True}, cv={}, biz={}, ctx={})
    employer = User(email=ACCOUNTS["employer"], pw=pw, name="Demo Shop Ltd", role="employer", verified=True, skills=[], prefs={}, cv={}, biz={}, ctx={},
                    company={"name": "Demo Shop Ltd", "description": "A small shop in Nairobi that sells phone accessories online.", "location": "Nairobi", "website": ""})
    admin = User(email=ACCOUNTS["admin"], pw=pw, name="Demo Admin", role="admin", skills=[], prefs={}, cv={}, biz={}, ctx={})
    db.session.add_all([learner, employer, admin])
    db.session.flush()
    jobs = [Job(title="Customer Support Trainee", employer="Demo Shop Ltd", location="Nairobi", mode="hybrid", skills=["Customer service", "Communication"], experience_level="entry", category="Customer support",
                requirements="Polite, clear communication. We train you on our tools.", description="Answer customer messages for an online shop.", deadline="2027-12-31", approved=True, owner_id=employer.id),
            Job(title="Online Orders Assistant", employer="Demo Shop Ltd", location="Remote (Kenya)", mode="remote", skills=["Data entry", "Online selling", "Computer basics"], experience_level="entry", category="Retail",
                requirements="Accurate typing and basic computer skills.", description="Record and track online orders.", deadline="2027-12-31", approved=True, owner_id=employer.id)]
    db.session.add_all(jobs)
    db.session.flush()
    db.session.add(Application(user_id=learner.id, job_id=jobs[0].id, status="shortlisted"))
    lines = [f"learner  {ACCOUNTS['learner']}  (individual, listening and simple-language preferences, Module 1 of Computer Basics already passed)",
             f"employer {ACCOUNTS['employer']}  (verified, 2 jobs, one shortlisted applicant)", f"admin    {ACCOUNTS['admin']}", f"password for all three: {DEMO_PASSWORD}"]
    module = Module.query.join(Module.course).filter(Module.position == 0, Module.available.is_(True)).first()
    if module:
        for topic in Topic.query.filter_by(module_id=module.id):
            db.session.add(TopicProgress(user_id=learner.id, topic_id=topic.id, completed=True, checks={str(i): True for i in range(len(topic.exercises))}))
        db.session.add(ExamAttempt(user_id=learner.id, module_id=module.id, score=100, passed=True))
    else:
        lines.append("(No curriculum loaded: run `flask --app run load-content` first to include course progress.)")
    db.session.commit()
    return lines
