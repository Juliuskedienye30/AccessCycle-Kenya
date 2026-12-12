#!/usr/bin/env python3
"""Check production .env values before starting the Docker deployment."""

import sys
from urllib.parse import urlparse


def load(path):
    env = {}
    with open(path, encoding="utf-8") as env_file:
        for line in env_file:
            stripped = line.strip()
            if not stripped or stripped.startswith("#") or "=" not in stripped:
                continue
            key, value = stripped.split("=", 1)
            value = value.strip()
            if value.startswith(("'", '"')):
                quote = value[0]
                closing_quote = value.find(quote, 1)
                if closing_quote != -1:
                    value = value[1:closing_quote]
            else:
                 value = value.split(" #", 1)[0].strip()
            env[key.strip()] = value
    return env


def _https_url(value, name, errors, origin_only=False):
    try:
        parsed = urlparse(value)
        hostname = parsed.hostname
        parsed.port
    except ValueError:
        errors.append(f"{name} must be a valid HTTPS {'origin' if origin_only else 'URL'}.")
        return
    if (
        parsed.scheme != "https"
        or not hostname
        or hostname == "localhost"
        or hostname.endswith((".example", ".example.com", ".example.org", ".example.net", ".invalid"))
        or parsed.username
        or parsed.password
        or parsed.query
        or parsed.fragment
        or (origin_only and parsed.path not in ("", "/"))
    ):
        errors.append(f"{name} must be a valid HTTPS {'origin' if origin_only else 'URL'}.")


def check(env):
    """Return (errors, warnings) for a production deployment environment."""
    errors, warnings = [], []
    password = env.get("POSTGRES_PASSWORD", "")
    if len(password) < 16 or "replace-with" in password.lower() or "change_me" in password.lower():
        errors.append("POSTGRES_PASSWORD must be at least 16 characters and not an example value.")

    secret = env.get("SECRET_KEY", "")
    if len(secret) < 32 or secret.lower() in ("dev-only", "change-me") or "replace-with" in secret.lower():
        errors.append("SECRET_KEY must be at least 32 characters and not an example value.")

    for key in ("FRONTEND_URL", "VITE_API_URL"):
        value = env.get(key, "")
        if not value:
            errors.append(f"{key} is required.")
        else:
            _https_url(value, key, errors, origin_only=True)

    raw_origins = env.get("CORS_ORIGINS", "").split(",")
    origins = [origin.strip() for origin in raw_origins if origin.strip()]
    if not origins or any(not origin.strip() for origin in raw_origins):
        errors.append("CORS_ORIGINS is required and must contain at least one HTTPS origin.")
    else:
        for origin in origins:
            _https_url(origin, "Each CORS_ORIGINS entry", errors, origin_only=True)
        if any(origin != origin.strip() for origin in raw_origins):
            errors.append("CORS_ORIGINS entries must not have spaces around them.")

    if not env.get("AI_API_KEY") or not env.get("AI_MODEL"):
        warnings.append("AI_API_KEY / AI_MODEL are empty: AI-assisted features will be unavailable.")
    if not env.get("SMTP_HOST"):
        warnings.append("SMTP_HOST is empty: password-reset emails cannot be sent.")
    return errors, warnings


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else ".env"
    try:
        errors, warnings = check(load(path))
    except FileNotFoundError:
        sys.exit(f"{path} not found. Copy .env.production.example to .env first.")
    for warning in warnings:
        print("WARNING:", warning)
    for error in errors:
        print("ERROR:  ", error)
    print("Not ready to deploy." if errors else "Ready to deploy." + (" (see warnings)" if warnings else ""))
    sys.exit(1 if errors else 0)
