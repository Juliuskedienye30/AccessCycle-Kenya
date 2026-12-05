"""One AI provider (OpenAI-compatible). Every function returns None on failure; callers must never fabricate output."""
import json
import logging
import os
import time
import urllib.error
import urllib.request

log = logging.getLogger("inua.ai")

KW={"Communication":["communicat","english","kiswahili"],"Customer service":["customer","client support"],"Computer basics":["computer","ms office","email"],"CRM tools":["crm","zendesk","hubspot"],"Data entry":["data entry","typing"],"Social media":["social media","facebook","instagram","tiktok"],"Content writing":["writ","content","copy"],"Graphic design":["design","canva","photoshop"],"Freelancing":["freelanc","gig"],"Online selling":["online shop","e-commerce","selling"]}


def configured():
    return bool(os.getenv("AI_API_KEY") and os.getenv("AI_MODEL"))


def _http_error_detail(error):
    """Extract a safe provider error message without leaking the configured API key."""
    detail = ""
    try:
        body = error.read()
        if isinstance(body, bytes):
            body = body.decode("utf-8", errors="replace")
        try:
            payload = json.loads(body)
            detail = payload.get("error", {}).get("message", "") if isinstance(payload, dict) else ""
        except json.JSONDecodeError:
            detail = body
    except Exception:
        detail = getattr(error, "reason", "")
    detail = detail or getattr(error, "reason", "") or ""
    api_key = os.getenv("AI_API_KEY")
    if api_key:
        detail = detail.replace(api_key, "[redacted]")
    return detail.strip()


def _post(body, timeout=30, attempts=2):
    """POST to /chat/completions. Retries once on network errors, 429 and 5xx. Returns parsed JSON or None."""
    base = os.getenv("AI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    for attempt in range(attempts):
        try:
            req = urllib.request.Request(base + "/chat/completions", json.dumps(body).encode(),
                                         {"Content-Type": "application/json",
                                          "Authorization": "Bearer " + os.getenv("AI_API_KEY", ""),
                                          "User-Agent": "INUA-AI/1.0"})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.load(resp)
        except urllib.error.HTTPError as e:
            log.warning("AI provider HTTP %s", e.code)
            if e.code < 500 and e.code != 429:
                return None  # a client error will not fix itself on retry
        except Exception as e:
            log.warning("AI provider error: %s", type(e).__name__)
        time.sleep(0.5 * (attempt + 1))
    return None


def _message(body, timeout=30):
    data = _post(body, timeout)
    try:
        return data["choices"][0]["message"] if data else None
    except (KeyError, IndexError, TypeError):
        return None


def llm(prompt, system):
    if not configured():
        return None
    m = _message({"model": os.getenv("AI_MODEL"), "messages": [{"role": "system", "content": system}, {"role": "user", "content": prompt}]})
    return (m or {}).get("content")


def vision(b64, mime, prompt):
    model = os.getenv("AI_VISION_MODEL") or os.getenv("AI_MODEL")
    if not (os.getenv("AI_API_KEY") and model):
        return None
    content = [{"type": "text", "text": prompt}, {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}}]
    m = _message({"model": model, "messages": [{"role": "user", "content": content}]}, timeout=45)
    return (m or {}).get("content")


def chat_tools(messages, tools):
    """OpenAI-compatible function calling. Returns the assistant message dict or None."""
    if not configured():
        return None
    return _message({"model": os.getenv("AI_MODEL"), "messages": messages, "tools": tools, "tool_choice": "auto"})
