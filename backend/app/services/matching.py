"""Skill matching. Uses skills only: disability and accessibility preferences are never inputs."""
from ..models import Course, Job, Progress


def match(user, job):
    have = [s for s in job.skills if s in (user.skills or [])]
    gap = [s for s in job.skills if s not in have]
    return {"score": len(have), "total": len(job.skills), "matched": have, "gap": gap}


def course_for(skill):
    return next((c for c in Course.query.all() if skill in c.grants), None)


def done_ids(user):
    return {p.lesson_id for p in Progress.query.filter_by(user_id=user.id)}


def job_dict(user, job):
    m = match(user, job)
    c = course_for(m["gap"][0]) if m["gap"] else None
    return {"id": job.id, "title": job.title, "employer": job.employer, "location": job.location, "mode": job.mode, "deadline": job.deadline,
            "skills": job.skills, "requirements": job.requirements, "experience_level": job.experience_level, "category": job.category,
            "description": job.description, "match": m,
            "source_type": job.source_type, "source_name": job.source_name, "source_url": job.source_url,
            "accessibility": {"status": "verified" if job.accessibility_verified else "reported" if job.accessibility_details else "unknown",
                              "details": job.accessibility_details or "", "evidence": job.accessibility_evidence or ""},
            "next_step": ({"type": "learn", "course_id": c.id, "course": c.title} if c else {"type": "prepare_cv"})}


def search_jobs(user, mode=None, accessibility=None):
    query = Job.query.filter_by(approved=True, closed=False)
    if mode:
        query = query.filter_by(mode=mode)
    if accessibility == "verified":
        query = query.filter_by(accessibility_verified=True)
    elif accessibility == "reported":
        query = query.filter_by(accessibility_verified=False).filter(Job.accessibility_details.isnot(None), Job.accessibility_details != "")
    jobs = [job_dict(user, job) for job in query]
    priority = {"verified": 2, "reported": 1, "unknown": 0}
    return sorted(jobs, key=lambda d: (-priority[d["accessibility"]["status"]], -d["match"]["score"] / d["match"]["total"]))
