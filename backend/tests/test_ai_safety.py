import unittest, sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from app.ai.orchestrator import intent_of
from app.ai.provider import llm, vision
class T(unittest.TestCase):
    def test_intents(s):
        for m, i in [("I need a remote job", "work"), ("Help me create a CV", "cv"), ("I want to start a business", "business"), ("I know nothing about digital marketing", "learn"), ("Translate this into Kiswahili", "language"), ("hello", "unknown")]: s.assertEqual(intent_of(m), i)
    def test_provider_never_fabricates_without_key(s):
        for k in ("AI_API_KEY", "AI_MODEL", "AI_VISION_MODEL"): os.environ.pop(k, None)
        s.assertIsNone(llm("x", "y")); s.assertIsNone(vision("", "image/png", "x"))
if __name__ == "__main__": unittest.main()
