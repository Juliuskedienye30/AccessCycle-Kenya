"""Tests for rate limiting, token revocation, password reset, account deletion, uploads, quotas, headers."""
import io
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image

import fake_llm
from app import create_app, ratelimit
from app.extensions import db
from app.models import Interaction, User

PW = "correct-horse-battery"


def png_bytes(size=(4, 4)):
    buf = io.BytesIO()
    Image.new("RGB", size).save(buf, "PNG")
    return buf.getvalue()


class SecurityTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app({"SQLALCHEMY_DATABASE_URI": "sqlite://", "TESTING": True, "RATELIMIT_IN_TESTS": True})
        self.c = self.app.test_client()

    def register(self, email="amina@example.org", pw=PW):
        r = self.c.post("/api/auth/register", json={"email": email, "password": pw})
        return r, {"Authorization": "Bearer " + r.json["token"]} if r.status_code == 201 else {}

    def test_password_policy(self):
        for bad in ("short", "1234567890", "amina-password-1"):
            self.assertEqual(self.c.post("/api/auth/register", json={"email": "amina@example.org", "password": bad}).status_code, 400)

    def test_login_is_rate_limited_per_email(self):
        self.register()
        codes = [self.c.post("/api/auth/login", json={"email": "amina@example.org", "password": "wrong-password"}).status_code for _ in range(10)]
        self.assertEqual(codes[:8], [401] * 8)
        self.assertEqual(codes[8], 429)
        r = self.c.post("/api/auth/login", json={"email": "amina@example.org", "password": PW})
        self.assertEqual(r.status_code, 429)
        self.assertIn("Retry-After", r.headers)

    def test_logout_all_revokes_old_tokens(self):
        _, h = self.register()
        self.assertEqual(self.c.get("/api/profile", headers=h).status_code, 200)
        self.assertEqual(self.c.post("/api/auth/logout-all", headers=h).status_code, 200)
        self.assertEqual(self.c.get("/api/profile", headers=h).status_code, 401)

    def test_change_password_revokes_and_validates(self):
        _, h = self.register()
        self.assertEqual(self.c.post("/api/auth/change-password", json={"current_password": "nope", "new_password": "another-long-pass"}, headers=h).status_code, 400)
        r = self.c.post("/api/auth/change-password", json={"current_password": PW, "new_password": "another-long-pass"}, headers=h)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(self.c.get("/api/profile", headers=h).status_code, 401)
        self.assertEqual(self.c.get("/api/profile", headers={"Authorization": "Bearer " + r.json["token"]}).status_code, 200)

    def test_password_reset_flow_and_single_use(self):
        self.register()
        sent = []
        with mock.patch("app.routes.auth.send_mail", lambda to, subject, body: sent.append((to, body))):
            r = self.c.post("/api/auth/forgot", json={"email": "amina@example.org"})
            self.assertEqual(r.status_code, 202)
            unknown = self.c.post("/api/auth/forgot", json={"email": "nobody@example.org"})
            self.assertEqual(unknown.json, r.json)       # same answer: no account enumeration
        self.assertEqual(len(sent), 1)
        token = sent[0][1].split("token=")[1].split()[0]
        self.assertEqual(self.c.post("/api/auth/reset", json={"token": token, "new_password": "short"}).status_code, 400)
        self.assertEqual(self.c.post("/api/auth/reset", json={"token": token, "new_password": "a-brand-new-passphrase"}).status_code, 200)
        self.assertEqual(self.c.post("/api/auth/reset", json={"token": token, "new_password": "yet-another-passphrase"}).status_code, 400)
        self.assertEqual(self.c.post("/api/auth/login", json={"email": "amina@example.org", "password": "a-brand-new-passphrase"}).status_code, 200)
        self.assertEqual(self.c.post("/api/auth/reset", json={"token": "garbage", "new_password": "a-brand-new-passphrase"}).status_code, 400)

    def test_delete_account_removes_data_and_anonymises_usage(self):
        _, h = self.register()
        self.c.post("/api/ai/chat", json={"message": "I need a remote job"}, headers=h)
        self.assertEqual(self.c.delete("/api/profile", json={"password": "wrong"}, headers=h).status_code, 400)
        self.assertEqual(self.c.delete("/api/profile", json={"password": PW}, headers=h).status_code, 200)
        self.assertEqual(self.c.post("/api/auth/login", json={"email": "amina@example.org", "password": PW}).status_code, 401)
        with self.app.app_context():
            self.assertEqual(User.query.count(), 0)
            self.assertTrue(all(i.user_id is None for i in Interaction.query.all()))

    def test_admin_account_cannot_self_delete(self):
        _, h = self.register()
        with self.app.app_context():
            User.query.first().role = "admin"
            db.session.commit()
        self.assertEqual(self.c.delete("/api/profile", json={"password": PW}, headers=h).status_code, 400)

    def test_security_headers_and_health(self):
        r = self.c.get("/api/health")
        self.assertEqual(r.json["status"], "ok")
        self.assertEqual(r.headers["X-Content-Type-Options"], "nosniff")
        self.assertEqual(r.headers["X-Frame-Options"], "DENY")
        self.assertIn("X-Request-ID", r.headers)

    def test_errors_do_not_leak_details(self):
        r = self.c.get("/api/nope")
        self.assertEqual(r.status_code, 404)
        self.assertNotIn("Traceback", r.get_data(as_text=True))

    def test_image_upload_validation(self):
        _, h = self.register()
        post = lambda data, name="a.png": self.c.post("/api/ai/image", data={"image": (io.BytesIO(data), name)}, headers=h)
        self.assertEqual(post(b"not an image").status_code, 400)
        self.assertEqual(post(b"<svg xmlns='http://www.w3.org/2000/svg'></svg>", "a.svg").status_code, 400)
        self.assertEqual(post(png_bytes()).status_code, 503)    # valid image, but no AI provider configured: honest failure

    def test_production_refuses_weak_secret(self):
        with mock.patch.dict(os.environ, {"APP_ENV": "production", "SECRET_KEY": "change-me"}):
            with self.assertRaises(RuntimeError):
                create_app({"SQLALCHEMY_DATABASE_URI": "sqlite://"})


class QuotaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = fake_llm.start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()

    def test_daily_ai_quota(self):
        env = {"AI_API_KEY": "k", "AI_MODEL": "m", "AI_BASE_URL": f"http://127.0.0.1:{self.srv.server_port}/v1", "AI_DAILY_LIMIT": "2"}
        with mock.patch.dict(os.environ, env):
            app = create_app({"SQLALCHEMY_DATABASE_URI": "sqlite://", "TESTING": True})
            c = app.test_client()
            token = c.post("/api/auth/register", json={"email": "amina@example.org", "password": PW}).json["token"]
            h = {"Authorization": "Bearer " + token}
            codes = [c.post("/api/ai/chat", json={"message": "hello there"}, headers=h).status_code for _ in range(3)]
        self.assertEqual(codes, [200, 200, 429])


if __name__ == "__main__":
    unittest.main()
