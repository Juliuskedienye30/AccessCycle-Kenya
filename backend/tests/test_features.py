"""Preferences, learning plans, interview questions, employer pipeline, admin moderation, and the golden journey."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from app import create_app
from app.extensions import db
from app.models import Lesson, User

PW = "correct-horse-battery"


class Base(unittest.TestCase):
    def setUp(self):
        self.app = create_app({"SQLALCHEMY_DATABASE_URI": "sqlite://", "TESTING": True})
        self.c = self.app.test_client()

    def user(self, email, role="individual"):
        r = self.c.post("/api/auth/register", json={"email": email, "password": PW, "role": role, "name": email.split("@")[0].title()})
        return {"Authorization": "Bearer " + r.json["token"]}

    def real(self, jid):
        """Treat a seeded sample job as a real vacancy (sample listings cannot be applied to)."""
        from app.models import Job
        with self.app.app_context():
            db.session.get(Job, jid).sample = False
            db.session.commit()

    def make_admin(self, email="boss@example.org"):
        self.user(email)
        with self.app.app_context():
            User.query.filter_by(email=email).first().role = "admin"
            db.session.commit()
        token = self.c.post("/api/auth/login", json={"email": email, "password": PW}).json["token"]
        return {"Authorization": "Bearer " + token}


class AccessibilityTests(Base):
    def test_preferences_validated_and_stored(self):
        h = self.user("a@example.org")
        bad = self.c.put("/api/accessibility", json={"simple_language": "yes"}, headers=h)
        self.assertEqual(bad.status_code, 400)
        self.assertEqual(self.c.put("/api/accessibility", json={"language": "fr"}, headers=h).status_code, 400)
        ok = self.c.put("/api/accessibility", json={"language": "sw", "output_mode": "audio", "simple_language": True, "reduce_scrolling": True, "onboarded": True, "unknown": 1}, headers=h)
        self.assertEqual(ok.json["prefs"], {"language": "sw", "output_mode": "audio", "simple_language": True, "reduce_scrolling": True, "onboarded": True})

    def test_simple_language_changes_lesson_text(self):
        h = self.user("a@example.org")
        lid = self.c.get("/api/learning/courses", headers=h).json["courses"][0]["lessons"][0]["id"]
        full = self.c.get(f"/api/learning/lessons/{lid}", headers=h).json["body"]
        self.c.put("/api/accessibility", json={"simple_language": True}, headers=h)
        simple = self.c.get(f"/api/learning/lessons/{lid}", headers=h).json["body"]
        self.assertNotEqual(full, simple)
        self.assertLess(len(simple), len(full))


class LearningAndCareerTests(Base):
    def test_learning_plan_from_goal(self):
        h = self.user("a@example.org")
        plan = self.c.get("/api/learning/plan", query_string={"goal": "I know nothing about digital marketing"}, headers=h).json
        self.assertTrue(plan["matched"])
        self.assertEqual((plan["course"]["title"], plan["level"], len(plan["steps"])), ("Digital Marketing", "beginner", 3))
        self.assertIsNotNone(plan["next_lesson_id"])
        self.assertFalse(self.c.get("/api/learning/plan", query_string={"goal": "quantum physics"}, headers=h).json["matched"])

    def test_content_size(self):
        h = self.user("a@example.org")
        self.assertEqual(sum(len(c["lessons"]) for c in self.c.get("/api/learning/courses", headers=h).json["courses"]), 15)
        self.assertEqual(len(self.c.get("/api/jobs", headers=h).json["jobs"]), 14)

    def test_interview_questions_follow_the_job(self):
        h = self.user("a@example.org")
        qs = self.c.get("/api/career/interview/questions", query_string={"job_id": 1}, headers=h).json
        self.assertEqual(qs["job"], "Remote Customer Support Agent")
        self.assertTrue(any("unhappy customer" in q for q in qs["questions"]))
        self.assertLessEqual(len(qs["questions"]), 5)

    def test_optional_cv_sections_are_not_required_and_never_invented(self):
        h = self.user("a@example.org")
        self.c.put("/api/career/cv", json={"name": "Amina", "role": "Support", "experience": "x", "education": "y"}, headers=h)
        self.c.put("/api/profile", json={"skills": ["Communication"]}, headers=h)
        cv = self.c.get("/api/career/cv", headers=h).json
        self.assertEqual(cv["missing"], [])
        self.assertIsNone(cv["sections"]["projects"])


class EmployerAndAdminTests(Base):
    def test_employer_pipeline_and_privacy(self):
        admin, emp, cand = self.make_admin(), self.user("shop@example.org", "employer"), self.user("amina@example.org")
        self.c.put("/api/employer/company", json={"name": "Shop Ltd", "description": "We sell"}, headers=emp)
        created = self.c.post("/api/employer/jobs", json={"title": "Shop Helper", "skills": ["Customer service"], "mode": "remote"}, headers=emp)
        self.assertEqual(created.json["status"], "pending admin approval")
        jid = created.json["id"]
        self.assertEqual(self.c.get(f"/api/jobs/{jid}", headers=cand).status_code, 404)        # not public yet
        self.c.post(f"/api/admin/jobs/{jid}/approve", headers=admin)
        self.c.put("/api/accessibility", json={"sign_language_mode": True}, headers=cand)
        self.assertEqual(self.c.post(f"/api/jobs/{jid}/apply", json={"confirm": True}, headers=cand).status_code, 201)
        app_id = self.c.get("/api/employer/applications", headers=emp).json["applications"][0]["application_id"]
        row = self.c.get(f"/api/employer/jobs/{jid}", headers=emp).json["applicants"][0]
        self.assertIsNone(row["contact"])                                                      # email hidden until shortlisted
        self.assertNotIn("sign_language", str(row))
        self.assertEqual(self.c.post(f"/api/employer/applications/{app_id}/status", json={"status": "declined"}, headers=emp).status_code, 400)   # reason required
        self.assertEqual(self.c.post(f"/api/employer/applications/{app_id}/status", json={"status": "shortlisted"}, headers=emp).status_code, 200)
        self.assertEqual(self.c.get(f"/api/employer/jobs/{jid}", headers=emp).json["applicants"][0]["contact"], "amina@example.org")
        mine = self.c.get("/api/applications", headers=cand).json["applications"][0]
        self.assertEqual((mine["title"], mine["status"]), ("Shop Helper", "shortlisted"))

    def test_other_employers_cannot_touch_a_job(self):
        a, b = self.user("a@example.org", "employer"), self.user("b@example.org", "employer")
        jid = self.c.post("/api/employer/jobs", json={"title": "Job A", "skills": ["Data entry"]}, headers=a).json["id"]
        self.assertEqual(self.c.get(f"/api/employer/jobs/{jid}", headers=b).status_code, 404)
        self.assertEqual(self.c.post(f"/api/employer/jobs/{jid}/close", headers=b).status_code, 404)

    def test_verified_employer_publishes_directly_and_edits_stay_live(self):
        admin, emp = self.make_admin(), self.user("shop@example.org", "employer")
        eid = [e["id"] for e in self.c.get("/api/admin/employers", headers=admin).json["employers"]][0]
        self.c.post(f"/api/admin/employers/{eid}/verify", json={"verified": True}, headers=admin)
        r = self.c.post("/api/employer/jobs", json={"title": "Shop Helper", "skills": ["Data entry"]}, headers=emp)
        self.assertEqual(r.json["status"], "published")
        self.assertEqual(self.c.put(f"/api/employer/jobs/{r.json['id']}", json={"title": "Shop Helper 2", "skills": ["Data entry"]}, headers=emp).json["status"], "published")
        self.assertEqual(self.c.post("/api/employer/jobs", json={"title": "x", "skills": []}, headers=emp).status_code, 400)

    def test_employer_ai_improve_is_honest_without_provider(self):
        emp = self.user("shop@example.org", "employer")
        self.assertEqual(self.c.post("/api/employer/ai/improve", json={"description": "We need a helper for the shop"}, headers=emp).status_code, 503)

    def test_admin_suspend_revokes_access(self):
        admin, h = self.make_admin(), self.user("amina@example.org")
        uid = [u["id"] for u in self.c.get("/api/admin/users", headers=admin).json["users"] if u["email"] == "amina@example.org"][0]
        self.assertEqual(self.c.post(f"/api/admin/users/{uid}/active", json={"active": False}, headers=admin).status_code, 200)
        self.assertEqual(self.c.get("/api/profile", headers=h).status_code, 401)
        self.assertEqual(self.c.post("/api/auth/login", json={"email": "amina@example.org", "password": PW}).status_code, 403)

    def test_admin_lesson_crud_and_authorization(self):
        admin, h = self.make_admin(), self.user("amina@example.org")
        lesson = {"title": "New lesson", "body": "Text", "question": "Q?", "options": ["a", "b"], "answer": 1}
        self.assertEqual(self.c.post("/api/admin/courses/1/lessons", json=lesson, headers=h).status_code, 403)
        self.assertEqual(self.c.post("/api/admin/courses/1/lessons", json={**lesson, "answer": 5}, headers=admin).status_code, 400)
        lid = self.c.post("/api/admin/courses/1/lessons", json=lesson, headers=admin).json["id"]
        self.assertEqual(self.c.put(f"/api/admin/lessons/{lid}", json={**lesson, "title": "Renamed"}, headers=admin).status_code, 200)
        self.assertEqual(self.c.delete(f"/api/admin/lessons/{lid}", headers=admin).status_code, 200)

    def test_report_moderation_flow(self):
        admin, h = self.make_admin(), self.user("amina@example.org")
        self.assertEqual(self.c.post("/api/jobs/1/report", json={"reason": "no"}, headers=h).status_code, 400)
        self.assertEqual(self.c.post("/api/jobs/1/report", json={"reason": "This looks like a scam"}, headers=h).status_code, 201)
        rid = self.c.get("/api/admin/reports", headers=admin).json["reports"][0]["id"]
        self.assertEqual(self.c.post(f"/api/admin/reports/{rid}/resolve", json={"action": "unpublish"}, headers=admin).status_code, 200)
        self.assertEqual(self.c.get("/api/jobs/1", headers=h).status_code, 404)
        self.assertEqual(self.c.get("/api/admin/stats", headers=admin).json["open_reports"], 0)


class GoldenJourney(Base):
    """The demo from the spec: remote job -> gap -> lesson -> CV -> interview -> confirmed application."""
    def test_remote_job_to_confirmed_application(self):
        c, h = self.c, self.user("amina@example.org")
        c.put("/api/accessibility", json={"onboarded": True, "simple_language": True, "output_mode": "audio"}, headers=h)
        c.put("/api/profile", json={"skills": ["Communication", "Customer service", "Computer basics"]}, headers=h)
        chat = c.post("/api/ai/chat", json={"message": "I need a remote job"}, headers=h).json
        self.assertEqual(chat["next"], {"type": "learn", "course_id": 1, "course": "Computer Basics"})
        job = chat["jobs"][0]
        self.assertEqual(job["match"]["gap"], ["CRM tools"])
        self.assertIn("Missing: CRM tools", c.get(f"/api/jobs/{job['id']}/explain", headers=h).json["text"])
        for lesson in c.get("/api/learning/courses", headers=h).json["courses"][0]["lessons"]:
            with self.app.app_context():
                correct = db.session.get(Lesson, lesson["id"]).answer
            c.post(f"/api/learning/lessons/{lesson['id']}/answer", json={"answer": correct}, headers=h)
        self.assertEqual(c.get(f"/api/jobs/{job['id']}", headers=h).json["match"]["gap"], [])
        c.put("/api/career/cv", json={"name": "Amina", "role": "Customer Support", "experience": "Helped customers at my aunt's shop", "education": "KCSE"}, headers=h)
        self.assertEqual(c.get("/api/career/cv", headers=h).json["missing"], [])
        qs = c.get("/api/career/interview/questions", query_string={"job_id": job["id"]}, headers=h).json["questions"]
        self.assertEqual(c.post("/api/career/interview/evaluate", json={"answer": "When I worked at the shop I helped 20 customers a day"}, headers=h).status_code, 200)
        self.real(job["id"])
        self.assertEqual(c.post(f"/api/jobs/{job['id']}/apply", json={}, headers=h).status_code, 400)           # no confirmation: nothing is submitted
        self.assertEqual(c.post(f"/api/jobs/{job['id']}/apply", json={"confirm": True}, headers=h).status_code, 201)
        self.assertGreaterEqual(len(qs), 3)
        self.assertEqual(c.get("/api/applications", headers=h).json["applications"][0]["status"], "submitted")


if __name__ == "__main__":
    unittest.main()
