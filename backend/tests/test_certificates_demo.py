"""Certificates, demo data, profile name, and complete deletion of learning data."""
import json
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from app import create_app
from app.demo import ACCOUNTS, DEMO_PASSWORD, seed_demo
from app.models import Course, ExamAttempt, TopicProgress, User
from app.routes.curriculum import load_content

CONTENT = os.path.join(os.path.dirname(os.path.dirname(__file__)), "content")


class Base(unittest.TestCase):
    def setUp(self):
        self.app = create_app({"SQLALCHEMY_DATABASE_URI": "sqlite://", "TESTING": True})
        self.c = self.app.test_client()
        with self.app.app_context():
            load_content(CONTENT)
            seed_demo()

    def login(self, who):
        r = self.c.post("/api/auth/login", json={"email": ACCOUNTS[who], "password": DEMO_PASSWORD})
        return {"Authorization": "Bearer " + r.json["token"]}

    def module_id(self):
        with self.app.app_context():
            return Course.query.filter_by(title="Computer Basics").first().modules[0].id


class DemoTests(Base):
    def test_demo_accounts_have_realistic_state(self):
        h = self.login("learner")
        p = self.c.get("/api/profile", headers=h).json
        self.assertEqual((p["name"], p["prefs"]["onboarded"], "Customer service" in p["skills"]), ("Amina Wanjiku", True, True))
        self.assertEqual(self.c.get("/api/applications", headers=h).json["applications"][0]["status"], "shortlisted")
        emp = self.login("employer")
        self.assertEqual(len(self.c.get("/api/employer/jobs", headers=emp).json["jobs"]), 2)
        self.assertEqual(self.c.get("/api/admin/stats", headers=self.login("admin")).status_code, 200)

    def test_demo_seed_is_idempotent_and_refused_in_production(self):
        with self.app.app_context():
            self.assertEqual(seed_demo(), ["Demo accounts already exist."])
        env = {"APP_ENV": "production", "SECRET_KEY": "x" * 40}
        with mock.patch.dict(os.environ, env):
            app = create_app({"SQLALCHEMY_DATABASE_URI": "sqlite://", "TESTING": True})
            result = app.test_cli_runner().invoke(args=["seed-demo"])
        self.assertNotEqual(result.exit_code, 0)
        self.assertIn("Refusing", result.output)


class CertificateTests(Base):
    def test_certificate_requires_a_passed_exam_and_can_be_verified_publicly(self):
        mid = self.module_id()
        h = self.login("learner")
        cert = self.c.get(f"/api/curriculum/modules/{mid}/certificate", headers=h).json
        self.assertEqual((cert["name"], cert["score"], cert["course"]), ("Amina Wanjiku", 100, "Computer Basics"))
        public = self.c.get(f"/api/certificates/{cert['code']}")                  # no login needed
        self.assertEqual(public.json["valid"], True)
        self.assertEqual(public.json["module"], cert["module"])
        self.assertNotIn("email", json.dumps(public.json))
        self.assertEqual(self.c.get(f"/api/curriculum/modules/{mid}/certificate", headers=self.login("employer")).status_code, 403)

    def test_tampered_codes_are_invalid(self):
        mid = self.module_id()
        code = self.c.get(f"/api/curriculum/modules/{mid}/certificate", headers=self.login("learner")).json["code"]
        self.assertEqual(self.c.get("/api/certificates/" + code[:-3] + "abc").status_code, 404)
        self.assertEqual(self.c.get("/api/certificates/garbage").json["valid"], False)

    def test_certificate_becomes_invalid_when_account_is_deleted(self):
        mid = self.module_id()
        h = self.login("learner")
        code = self.c.get(f"/api/curriculum/modules/{mid}/certificate", headers=h).json["code"]
        self.assertEqual(self.c.delete("/api/profile", json={"password": DEMO_PASSWORD}, headers=h).status_code, 200)
        self.assertEqual(self.c.get("/api/certificates/" + code).status_code, 404)
        with self.app.app_context():                                               # learning data is deleted with the account
            self.assertEqual((TopicProgress.query.count(), ExamAttempt.query.count()), (0, 0))


class ProfileNameTest(Base):
    def test_name_can_be_changed(self):
        h = self.login("learner")
        self.c.put("/api/profile", json={"name": "  Amina W.  "}, headers=h)
        self.assertEqual(self.c.get("/api/profile", headers=h).json["name"], "Amina W.")


if __name__ == "__main__":
    unittest.main()
