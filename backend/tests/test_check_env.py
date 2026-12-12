"""Production environment preflight checks."""

import importlib.util
import os
import tempfile
import unittest


SCRIPT = os.path.join(os.path.dirname(__file__), "..", "..", "scripts", "check_env.py")
SPEC = importlib.util.spec_from_file_location("check_env", SCRIPT)
check_env = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(check_env)

GOOD = {
    "POSTGRES_PASSWORD": "x" * 24,
    "SECRET_KEY": "y" * 40,
    "CORS_ORIGINS": "https://inua.ke",
    "FRONTEND_URL": "https://inua.ke",
    "VITE_API_URL": "https://api.inua.ke",
    "AI_API_KEY": "key",
    "AI_MODEL": "model",
    "SMTP_HOST": "smtp.example.org",
}


class CheckEnvTests(unittest.TestCase):
    def test_complete_config_is_ready_without_warnings(self):
        self.assertEqual(check_env.check(GOOD), ([], []))

    def test_weak_secrets_and_insecure_urls_block_deployment(self):
        env = {
            **GOOD,
            "POSTGRES_PASSWORD": "short",
            "SECRET_KEY": "dev-only",
            "CORS_ORIGINS": "http://inua.example.org",
            "VITE_API_URL": "https://api.example.org/path",
        }
        errors, _ = check_env.check(env)
        self.assertEqual(len(errors), 4)

    def test_examples_and_malformed_urls_block_deployment(self):
        env = {
            **GOOD,
            "FRONTEND_URL": "https://inua.example.org",
            "VITE_API_URL": "https://[::1",
        }
        errors, _ = check_env.check(env)
        self.assertEqual(len(errors), 2)

    def test_missing_optional_services_are_warnings(self):
        env = {**GOOD, "AI_API_KEY": "", "SMTP_HOST": ""}
        env.pop("AI_MODEL")
        self.assertEqual(check_env.check(env), ([], [
            "AI_API_KEY / AI_MODEL are empty: AI-assisted features will be unavailable.",
            "SMTP_HOST is empty: password-reset emails cannot be sent.",
        ]))

    def test_env_parser_handles_comments_quotes_and_hashes_in_values(self):
        with tempfile.NamedTemporaryFile("w", suffix=".env", delete=False) as env_file:
            env_file.write(
                "# comment\n"
                "FRONTEND_URL=\"https://inua.ke\" # trailing comment\n"
                "POSTGRES_PASSWORD='secret#with-hash'\n"
            )
            path = env_file.name
        try:
            env = check_env.load(path)
        finally:
            os.unlink(path)
        self.assertEqual(env["FRONTEND_URL"], "https://inua.ke")
        self.assertEqual(env["POSTGRES_PASSWORD"], "secret#with-hash")


if __name__ == "__main__":
    unittest.main()
