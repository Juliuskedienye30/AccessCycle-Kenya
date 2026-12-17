import unittest
from types import SimpleNamespace

from app.services.cv import build_cv


class CvServiceTests(unittest.TestCase):
    def test_cv_uses_profile_name_and_does_not_ask_for_it_again(self):
        user = SimpleNamespace(
            name="Amina Njeri",
            cv={"name": "Old CV name", "role": "Support"},
            skills=["Communication"],
        )

        cv = build_cv(user)

        self.assertEqual(cv["sections"]["name"], "Amina Njeri")
        self.assertNotIn("name", cv["missing"])
        self.assertIn("experience", cv["missing"])


if __name__ == "__main__":
    unittest.main()
