#!/usr/bin/env python3
"""Checks a .env file before deploying.  Usage: python scripts/check_env.py [path-to-.env]   (exit code 1 when something blocks a launch)."""
import sys


def load(path):
    env = {}
    for line in open(path, encoding="utf-8"):
        line = line.split("#", 1)[0].strip() if not line.lstrip().startswith("#") else ""
        if "=" in line:
            key, value = line.split("=", 1)
            env[key.strip()] = value.strip().strip('"').strip("'")
    return env


def check(env):
    """Returns (errors, warnings)."""
    errors, warnings = [], []
    domain = env.get("DOMAIN", "")
    if not domain or "your-domain" in domain or domain.startswith("http") or "/" in domain or " " in domain:
        errors.append("DOMAIN must be the bare address people visit, for example inua.example.org (no https://, no path).")
    if len(env.get("POSTGRES_PASSWORD", "")) < 16 or "CHANGE_ME" in env.get("POSTGRES_PASSWORD", ""):
        errors.append("POSTGRES_PASSWORD must be at least 16 characters and not the placeholder. Run: sh scripts/generate-secrets.sh")
    if len(env.get("SECRET_KEY", "")) < 32 or "CHANGE_ME" in env.get("SECRET_KEY", "") or env.get("SECRET_KEY") in ("dev-only", "change-me"):
        errors.append("SECRET_KEY must be at least 32 random characters and not the placeholder. Run: sh scripts/generate-secrets.sh")
    if not env.get("AI_API_KEY") or not env.get("AI_MODEL"):
        warnings.append("AI_API_KEY / AI_MODEL are empty: the AI agent, poster reading, translation and AI summaries will say they are unavailable (rules still work).")
    if not env.get("SMTP_HOST"):
        warnings.append("SMTP_HOST is empty: people cannot receive password-reset emails.")
    if not env.get("CONTACT_EMAIL") or "your-domain" in env.get("CONTACT_EMAIL", ""):
        warnings.append("CONTACT_EMAIL is not set: the Contact page will show a placeholder address.")
    if env.get("SEED_SAMPLE_JOBS") == "1":
        warnings.append("SEED_SAMPLE_JOBS=1 adds sample jobs. Fine for staging; remove them (Admin, Jobs) before a real launch.")
    return errors, warnings


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else ".env"
    try:
        errors, warnings = check(load(path))
    except FileNotFoundError:
        sys.exit(f"{path} not found. Copy .env.production.example to .env first.")
    for w in warnings:
        print("WARNING:", w)
    for e in errors:
        print("ERROR:  ", e)
    print("Not ready to deploy." if errors else "Ready to deploy." + (" (see warnings)" if warnings else ""))
    sys.exit(1 if errors else 0)
