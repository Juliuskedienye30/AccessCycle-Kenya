"""The pre-deployment environment checker."""
import importlib.util
import os
import unittest

path = os.path.join(os.path.dirname(__file__), "..", "..", "scripts", "check_env.py")
spec = importlib.util.spec_from_file_location("check_env", path)
check_env = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_env)

GOOD = {"DOMAIN": "inua.example.org", "POSTGRES_PASSWORD": "x" * 24, "SECRET_KEY": "y" * 40, "AI_API_KEY": "k", "AI_MODEL": "m", "SMTP_HOST": "smtp.example.org", "CONTACT_EMAIL": "hello@inua.example.org"}


class CheckEnvTests(unittest.TestCase):
    def test_good_config_has_no_errors_or_warnings(self):
        self.assertEqual(check_env.check(GOOD), ([], []))

    def test_placeholders_and_weak_values_block_a_launch(self):
        errors, _ = check_env.check({"DOMAIN": "https://your-domain.example", "POSTGRES_PASSWORD": "CHANGE_ME", "SECRET_KEY": "short"})
        self.assertEqual(len(errors), 3)

    def test_missing_optional_services_are_warnings_not_errors(self):
        errors, warnings = check_env.check({**GOOD, "AI_API_KEY": "", "SMTP_HOST": "", "SEED_SAMPLE_JOBS": "1"})
        self.assertEqual(errors, [])
        self.assertEqual(len(warnings), 3)

    def test_env_file_parsing(self):
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".env", delete=False) as f:
            f.write("# comment\nDOMAIN=inua.example.org  # trailing\nSECRET_KEY=\"abc\"\n")
        env = check_env.load(f.name)
        os.unlink(f.name)
        self.assertEqual((env["DOMAIN"], env["SECRET_KEY"]), ("inua.example.org", "abc"))


if __name__ == "__main__":
    unittest.main()
