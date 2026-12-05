import unittest, sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(__file__))); sys.path.insert(0, os.path.dirname(__file__))
from app import create_app
from app.extensions import db
from app.models import User, Application
from app.ai.agent import TOOL_SCHEMAS
import fake_llm
class T(unittest.TestCase):
    @classmethod
    def setUpClass(c): c.srv = fake_llm.start()
    @classmethod
    def tearDownClass(c): c.srv.shutdown()
    def setUp(s):
        os.environ.update(AI_API_KEY="k", AI_MODEL="m", AI_BASE_URL=f"http://127.0.0.1:{s.srv.server_port}/v1")
        s.app = create_app({"SQLALCHEMY_DATABASE_URI": "sqlite://", "TESTING": True}); s.c = s.app.test_client()
        s.h = {"Authorization": "Bearer " + s.c.post("/api/auth/register", json={"email": "a@x.org", "password": "password123"}).json["token"]}
    def tearDown(s):
        for k in ("AI_API_KEY", "AI_MODEL", "AI_BASE_URL"): os.environ.pop(k, None)
    def chat(s, m, **kw): return s.c.post("/api/ai/chat", json={"message": m, **kw}, headers=s.h)
    def test_agent_chooses_tool_and_answers(s):
        r = s.chat("I need a remote job").json; s.assertEqual(r["mode"], "agent"); s.assertEqual(r["tools_used"], ["search_jobs"]); s.assertTrue(r["message"].startswith("Done."))
    def test_agent_saves_only_stated_skills(s):
        s.chat("I know Python and SQL"); s.assertEqual(s.c.get("/api/profile", headers=s.h).json["skills"], ["Python", "SQL"])
    def test_agent_cannot_apply(s):
        r = s.chat("please apply for me").json
        s.assertEqual(r["tools_used"], []); s.assertNotIn("apply_to_job", [t["function"]["name"] for t in TOOL_SCHEMAS])
        with s.app.app_context(): s.assertEqual(Application.query.count(), 0)
    def test_agent_loop_is_capped(s):
        r = s.chat("loop forever"); s.assertEqual(r.status_code, 200); s.assertIn("could not finish", r.json["message"])
    def test_history_accepted(s):
        s.assertEqual(s.chat("hi", history=[{"role": "user", "content": "x"}, {"role": "bad", "content": "y"}]).status_code, 200)
    def test_falls_back_to_rules_when_provider_down(s):
        os.environ["AI_BASE_URL"] = "http://127.0.0.1:9/v1"
        r = s.chat("I need a remote job").json; s.assertEqual(r["mode"], "rules"); s.assertEqual(r["next"]["type"], "add_skills")
        s.assertEqual(s.chat("hello there").status_code, 503)
if __name__ == "__main__": unittest.main()
