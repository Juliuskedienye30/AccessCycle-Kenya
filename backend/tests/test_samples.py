"""Sample listings are labelled, cannot be applied to, are off in production, and can be removed by an admin without touching real jobs."""
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from app import create_app
from app.extensions import db
from app.models import Course, Job, User
from app.seed import seed

PW = "correct-horse-battery"


class SampleJobTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app({"SQLALCHEMY_DATABASE_URI": "sqlite://", "TESTING": True})
        self.c = self.app.test_client()

    def user(self, email, role="individual"):
        r = self.c.post("/api/auth/register", json={"email": email, "password": PW, "role": role})
        return {"Authorization": "Bearer " + r.json["token"]}

    def test_sample_jobs_are_flagged_and_cannot_be_applied_to(self):
        h = self.user("amina@example.org")
        jobs = self.c.get("/api/jobs", headers=h).json["jobs"]
        self.assertTrue(jobs and all(j["sample"] for j in jobs))
        r = self.c.post(f"/api/jobs/{jobs[0]['id']}/apply", json={"confirm": True}, headers=h)
        self.assertEqual(r.status_code, 400)
        self.assertIn("sample listing", r.json["error"])
        self.assertEqual(self.c.get("/api/applications", headers=h).json["applications"], [])

    def test_real_employer_jobs_are_not_samples(self):
        emp = self.user("shop@example.org", "employer")
        jid = self.c.post("/api/employer/jobs", json={"title": "Real vacancy", "skills": ["Data entry"]}, headers=emp).json["id"]
        with self.app.app_context():
            self.assertFalse(db.session.get(Job, jid).sample)

    def test_seed_without_sample_jobs_still_creates_the_courses(self):
        app = create_app({"SQLALCHEMY_DATABASE_URI": "sqlite://", "TESTING": True, "AUTO_CREATE_DB": False})
        with app.app_context():
            db.drop_all()                               # start empty even when the suite runs on a shared PostgreSQL database
            db.create_all()
            seed(sample_jobs=False)
            self.assertEqual((Job.query.count(), Course.query.count()), (0, 5))
            seed(sample_jobs=True)
            seed(sample_jobs=True)                                    # running twice must not duplicate
            self.assertEqual(Job.query.filter_by(sample=True).count(), 14)

    def test_production_default_is_no_sample_jobs(self):
        app = create_app({"SQLALCHEMY_DATABASE_URI": "sqlite://", "TESTING": True, "AUTO_CREATE_DB": False})
        with app.app_context():
            db.drop_all()                               # start empty even when the suite runs on a shared PostgreSQL database
            db.create_all()
            with mock.patch.dict(os.environ, {"APP_ENV": "production"}):
                seed()
            self.assertEqual(Job.query.count(), 0)

    def test_admin_removes_only_sample_jobs(self):
        emp, cand = self.user("shop@example.org", "employer"), self.user("amina@example.org")
        real_id = self.c.post("/api/employer/jobs", json={"title": "Real vacancy", "skills": ["Data entry"]}, headers=emp).json["id"]
        self.user("boss@example.org")
        with self.app.app_context():
            User.query.filter_by(email="boss@example.org").first().role = "admin"
            db.session.get(Job, real_id).approved = True
            db.session.commit()
        admin = {"Authorization": "Bearer " + self.c.post("/api/auth/login", json={"email": "boss@example.org", "password": PW}).json["token"]}
        self.assertEqual(self.c.delete("/api/admin/jobs/sample", headers=cand).status_code, 403)
        self.assertEqual(self.c.delete("/api/admin/jobs/sample", headers=admin).json["removed"], 14)
        titles = [j["title"] for j in self.c.get("/api/jobs", headers=cand).json["jobs"]]
        self.assertEqual(titles, ["Real vacancy"])


class NoJobsYetTests(unittest.TestCase):
    """A real launch begins with no listings. Nothing may crash, and the person must be told plainly and given a next step."""
    def setUp(self):
        self.app = create_app({"SQLALCHEMY_DATABASE_URI": "sqlite://", "TESTING": True, "AUTO_CREATE_DB": False})
        with self.app.app_context():
            db.drop_all()
            db.create_all()
            seed(sample_jobs=False)
        self.c = self.app.test_client()
        token = self.c.post("/api/auth/register", json={"email": "amina@example.org", "password": PW}).json["token"]
        self.h = {"Authorization": "Bearer " + token}

    def test_asking_for_a_job_with_no_listings(self):
        for skills in ([], ["Customer service"]):
            self.c.put("/api/profile", json={"skills": skills}, headers=self.h)
            r = self.c.post("/api/ai/chat", json={"message": "I need a remote job"}, headers=self.h)
            self.assertEqual(r.status_code, 200)
            self.assertIn("no jobs listed yet", r.json["message"])
            self.assertEqual(r.json["next"], {"type": "learn"})

    def test_job_pages_work_with_no_listings(self):
        self.assertEqual(self.c.get("/api/jobs", headers=self.h).json["jobs"], [])
        self.assertEqual(self.c.get("/api/career/interview/questions", headers=self.h).status_code, 200)
        self.assertEqual(self.c.get("/api/jobs/1", headers=self.h).status_code, 404)


if __name__ == "__main__":
    unittest.main()
