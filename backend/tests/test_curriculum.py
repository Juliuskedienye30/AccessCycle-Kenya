"""Curriculum: content validity, gating, server-side grading, progress kept on reload, and course completion."""
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from app import create_app
from app.models import Course, Module
from app.routes.curriculum import load_content

CONTENT = os.path.join(os.path.dirname(os.path.dirname(__file__)), "content")
PW = "correct-horse-battery"


def course_json(name):
    return json.load(open(os.path.join(CONTENT, name), encoding="utf-8"))


class ContentFiles(unittest.TestCase):
    def test_every_course_has_at_least_ten_modules_and_valid_questions(self):
        files = [f for f in os.listdir(CONTENT) if f.endswith(".json")]
        self.assertEqual(len(files), 6)
        for f in files:
            data = course_json(f)
            self.assertGreaterEqual(len(data["modules"]), 10, f)
            for m in data["modules"]:
                self.assertTrue(m["title"] and m["topics"], f)
                for q in m["exam"]:
                    self.assertTrue(0 <= q["answer"] < len(q["options"]), f"{f}: {q['q']}")
                for t in m["topics"]:
                    for ex in t.get("exercises", []):
                        if ex["type"] == "choice":
                            self.assertTrue(0 <= ex["answer"] < len(ex["options"]), f"{f}: {ex['q']}")
                        else:
                            self.assertTrue(ex["task"] and ex["model_answer"])

    def test_written_modules_are_complete(self):
        written = 0
        for f in os.listdir(CONTENT):
            for m in course_json(f)["modules"]:
                if m["exam"]:
                    written += 1
                    self.assertGreaterEqual(len(m["exam"]), 8)
                    self.assertTrue(all(t.get("notes") and t.get("exercises") for t in m["topics"]), m["title"])
        self.assertEqual(written, 8)

class Flow(unittest.TestCase):
    def setUp(self):
        self.app = create_app({"SQLALCHEMY_DATABASE_URI": "sqlite://", "TESTING": True})
        self.c = self.app.test_client()
        with self.app.app_context():
            load_content(CONTENT)
        self.h = {"Authorization": "Bearer " + self.c.post("/api/auth/register", json={"email": "amina@example.org", "password": PW}).json["token"]}
        self.cb = course_json("computer-basics.json")["modules"][0]
        with self.app.app_context():
            self.course_id = Course.query.filter_by(title="Computer Basics").first().id

    def modules(self):
        return self.c.get(f"/api/curriculum/courses/{self.course_id}", headers=self.h).json["modules"]

    def test_new_course_is_created_with_written_modules_and_outline(self):
        data = course_json("data-structures-algorithms-cpp.json")
        with self.app.app_context():
            course = Course.query.filter_by(title=data["course"]).first()
            self.assertIsNotNone(course)
            self.assertEqual(course.grants, data["grants"])
            course_id = course.id
        modules = self.c.get(f"/api/curriculum/courses/{course_id}", headers=self.h).json["modules"]
        self.assertEqual(len(modules), 12)
        self.assertEqual([module["available"] for module in modules[:3]], [True, True, False])
        self.assertIn("Problem specification", modules[0]["title"])
        self.assertIn("Searching", modules[9]["title"])

    def test_course_listing_shows_modules_and_availability(self):
        mods = self.modules()
        self.assertEqual(len(mods), 12)
        self.assertEqual([m["available"] for m in mods[:3]], [True, True, False])
        listing = self.c.get("/api/curriculum/courses", headers=self.h).json["courses"]
        self.assertEqual({c["modules"] for c in listing}, {12})
        self.assertEqual(sorted(c["available_modules"] for c in listing), [1, 1, 1, 1, 2, 2])

    def test_outlined_module_is_honestly_unavailable(self):
        outline = self.modules()[2]
        self.assertEqual(self.c.get(f"/api/curriculum/topics/{outline['topics'][0]['id']}", headers=self.h).status_code, 404)
        self.assertEqual(self.c.get(f"/api/curriculum/modules/{outline['id']}/exam", headers=self.h).status_code, 404)

    def test_topic_never_leaks_answers(self):
        mod = self.modules()[0]
        body = json.dumps(self.c.get(f"/api/curriculum/topics/{mod['topics'][0]['id']}", headers=self.h).json)
        self.assertNotIn("model_answer", body)
        self.assertNotIn('"answer"', body)
        self.assertNotIn("explain", body)

    def test_exercises_gate_completion_and_exam_unlocks_after_all_topics(self):
        c, h, mod = self.c, self.h, self.modules()[0]
        self.assertEqual(c.get(f"/api/curriculum/modules/{mod['id']}/exam", headers=h).status_code, 403)
        first = mod["topics"][0]["id"]
        self.assertEqual(c.post(f"/api/curriculum/topics/{first}/complete", headers=h).status_code, 400)           # nothing done yet
        for t_json, t in zip(self.cb["topics"], mod["topics"]):
            for i, ex in enumerate(t_json["exercises"]):
                if ex["type"] == "choice":
                    wrong = (ex["answer"] + 1) % len(ex["options"])
                    self.assertFalse(c.post(f"/api/curriculum/topics/{t['id']}/check", json={"index": i, "answer": wrong}, headers=h).json["correct"])
                    self.assertTrue(c.post(f"/api/curriculum/topics/{t['id']}/check", json={"index": i, "answer": ex["answer"]}, headers=h).json["correct"])
                else:
                    self.assertEqual(c.post(f"/api/curriculum/topics/{t['id']}/practice", json={"index": i, "response": "ok"}, headers=h).status_code, 400)
                    r = c.post(f"/api/curriculum/topics/{t['id']}/practice", json={"index": i, "response": "My own written answer to the task."}, headers=h)
                    self.assertEqual(r.json["model_answer"], ex["model_answer"])
            self.assertEqual(c.post(f"/api/curriculum/topics/{t['id']}/complete", headers=h).status_code, 200)
        self.assertEqual(c.get(f"/api/curriculum/modules/{mod['id']}/exam", headers=h).status_code, 200)
        wrong = c.post(f"/api/curriculum/modules/{mod['id']}/exam", json={"answers": [(q["answer"] + 1) % len(q["options"]) for q in self.cb["exam"]]}, headers=h).json
        self.assertFalse(wrong["passed"])
        self.assertEqual(wrong["score"], 0)
        self.assertEqual(c.post(f"/api/curriculum/modules/{mod['id']}/exam", json={"answers": [0]}, headers=h).status_code, 400)
        ok = c.post(f"/api/curriculum/modules/{mod['id']}/exam", json={"answers": [q["answer"] for q in self.cb["exam"]]}, headers=h).json
        self.assertEqual((ok["score"], ok["passed"]), (100, True))
        self.assertFalse(ok["course_complete"])                          # other modules are still outlines: no skills are granted yet
        self.assertEqual(c.get("/api/profile", headers=h).json["skills"], [])
        after = self.modules()[0]
        self.assertTrue(after["passed"] and after["best_score"] == 100)


class Completion(unittest.TestCase):
    """A small fully-written course proves that finishing every module grants the course skills, and that reloading keeps progress."""
    def test_course_completion_grants_skills_and_reload_keeps_progress(self):
        mini = {"course": "Graphic Design", "modules": [{"title": "Only module", "summary": "s", "pass_mark": 50, "topics": [
            {"title": "Topic", "notes": "## Notes\nText", "exercises": [{"type": "choice", "q": "Q?", "options": ["a", "b"], "answer": 1, "explain": "because"}]}],
            "exam": [{"q": "E1", "options": ["a", "b"], "answer": 0, "explain": "x"}, {"q": "E2", "options": ["a", "b"], "answer": 1, "explain": "y"}]}]}
        with tempfile.TemporaryDirectory() as d:
            json.dump(mini, open(os.path.join(d, "mini.json"), "w"))
            app = create_app({"SQLALCHEMY_DATABASE_URI": "sqlite://", "TESTING": True})
            c = app.test_client()
            with app.app_context():
                load_content(d)
                cid = Course.query.filter_by(title="Graphic Design").first().id
            h = {"Authorization": "Bearer " + c.post("/api/auth/register", json={"email": "amina@example.org", "password": PW}).json["token"]}
            mod = c.get(f"/api/curriculum/courses/{cid}", headers=h).json["modules"][0]
            tid = mod["topics"][0]["id"]
            c.post(f"/api/curriculum/topics/{tid}/check", json={"index": 0, "answer": 1}, headers=h)
            c.post(f"/api/curriculum/topics/{tid}/complete", headers=h)
            with app.app_context():
                load_content(d)                                          # reload: ids and progress must survive
            self.assertEqual(c.get(f"/api/curriculum/courses/{cid}", headers=h).json["modules"][0]["topics"][0]["done"], True)
            res = c.post(f"/api/curriculum/modules/{mod['id']}/exam", json={"answers": [0, 1]}, headers=h).json
            self.assertTrue(res["passed"] and res["course_complete"])
            self.assertEqual(res["skills_added"], ["Graphic design"])
            self.assertIn("Graphic design", c.get("/api/profile", headers=h).json["skills"])


if __name__ == "__main__":
    unittest.main()
