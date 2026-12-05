import io
import json
import os
import unittest
from unittest.mock import MagicMock, patch
from urllib.error import HTTPError

from app.ai.provider import _http_error_detail, _post


class ProviderErrorTests(unittest.TestCase):
    def test_http_error_detail_redacts_api_key(self):
        key = "test-groq-secret"
        error = HTTPError(
            "https://provider.invalid/chat/completions",
            403,
            "Forbidden",
            {},
            io.BytesIO(json.dumps({"error": {"message": f"Key {key} has no access"}}).encode()),
        )
        with patch.dict(os.environ, {"AI_API_KEY": key}):
            detail = _http_error_detail(error)

        self.assertEqual(detail, "Key [redacted] has no access")
        self.assertNotIn(key, detail)

    def test_http_error_detail_handles_plain_text(self):
        error = HTTPError(
            "https://provider.invalid/chat/completions",
            403,
            "Forbidden",
            {},
            io.BytesIO(b"Access denied for this model"),
        )

        self.assertEqual(_http_error_detail(error), "Access denied for this model")

    def test_requests_identify_the_inua_client(self):
        response = MagicMock()
        response.__enter__.return_value = response
        response.read.return_value = b'{"ok": true}'
        with patch.dict(os.environ, {"AI_API_KEY": "test-key", "AI_BASE_URL": "https://provider.invalid/v1"}):
            with patch("app.ai.provider.urllib.request.urlopen", return_value=response) as urlopen:
                self.assertEqual(_post({"model": "test-model"}), {"ok": True})

        request = urlopen.call_args.args[0]
        self.assertEqual(request.get_header("User-agent"), "INUA-AI/1.0")


if __name__ == "__main__":
    unittest.main()
