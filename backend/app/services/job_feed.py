"""Import authorized partner job-feed exports using a normalized JSON contract."""
from datetime import date
import ipaddress
from urllib.parse import urlsplit

from ..extensions import db
from ..models import Job

MODES = {"remote", "hybrid", "on-site", "gig", "internship"}
LEVELS = {"entry", "intermediate", "senior"}
MAX_JOBS = 500



def _text(record, key, limit, required=False):
    value = record.get(key, "")
    if not isinstance(value, str):
        raise ValueError(f"{key} must be text")
    value = value.strip()
    if required and not value:
        raise ValueError(f"{key} is required")
    return value[:limit]


def _https_url(value):
    parsed = urlsplit(value)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("source_url must be a public HTTPS URL")
    hostname = parsed.hostname.lower().rstrip(".")
    if hostname == "localhost" or hostname.endswith((".localhost", ".local", ".internal")):
        raise ValueError("source_url must be a public HTTPS URL")
    try:
        address = ipaddress.ip_address(hostname)
    except ValueError:
        pass
    else:
        if not address.is_global:
            raise ValueError("source_url must be a public HTTPS URL")
    return value


def normalize_partner_feed(data):
    """Validate a provider-independent feed and return safe Job field dictionaries."""
    if not isinstance(data, dict):
        raise ValueError("Feed must be a JSON object")
    source_name = _text(data, "source_name", 120, required=True)
    rows = data.get("jobs")
    if not isinstance(rows, list) or len(rows) > MAX_JOBS:
        raise ValueError(f"jobs must be a list with no more than {MAX_JOBS} records")

    normalized = []
    seen_ids = set()
    for position, row in enumerate(rows, start=1):
        try:
            if not isinstance(row, dict):
                raise ValueError("job must be an object")
            title = _text(row, "title", 200, required=True)
            if len(title) < 3:
                raise ValueError("title must be at least 3 characters")
            employer = _text(row, "employer", 200, required=True)
            location = _text(row, "location", 120, required=True)
            mode = _text(row, "mode", 20, required=True)
            if mode not in MODES:
                raise ValueError("mode is invalid")
            level = _text(row, "experience_level", 30) or "entry"
            if level not in LEVELS:
                raise ValueError("experience_level is invalid")
            skills = row.get("skills")
            if not isinstance(skills, list) or not 1 <= len(skills) <= 20 or not all(isinstance(s, str) and s.strip() for s in skills):
                raise ValueError("skills must contain 1 to 20 non-empty strings")
            external_id = _text(row, "external_id", 200, required=True)
            if external_id in seen_ids:
                raise ValueError("external_id must be unique within the feed")
            seen_ids.add(external_id)
            source_url = _https_url(_text(row, "source_url", 500, required=True))
            deadline = _text(row, "deadline", 20)
            if deadline:
                date.fromisoformat(deadline)
            is_open = row.get("is_open", True)
            if not isinstance(is_open, bool):
                raise ValueError("is_open must be a boolean")
            normalized.append({
                "title": title,
                "employer": employer,
                "location": location,
                "mode": mode,
                "skills": [skill.strip()[:60] for skill in skills],
                "description": _text(row, "description", 4000),
                "requirements": _text(row, "requirements", 4000),
                "experience_level": level,
                "category": _text(row, "category", 40),
                "deadline": deadline,
                "source_type": "partner",
                "source_name": source_name,
                "external_id": external_id,
                "source_url": source_url,
                "accessibility_details": _text(row, "accessibility_details", 2000),
                "accessibility_evidence": None,
                "accessibility_verified": False,
                "approved": False,
                "closed": not is_open,
                "owner_id": None,
            })
        except ValueError as exc:
            raise ValueError(f"jobs[{position - 1}]: {exc}") from exc
    return normalized


def import_partner_feed(data):
    """Upsert feed records; new or materially changed listings require admin approval."""
    records = normalize_partner_feed(data)
    created = updated = unchanged = 0
    review_fields = ("title", "employer", "location", "mode", "skills", "description", "requirements",
                     "experience_level", "category", "deadline", "source_url", "accessibility_details", "closed")
    for values in records:
        job = Job.query.filter_by(source_type="partner", source_name=values["source_name"], external_id=values["external_id"]).first()
        if job is None:
            db.session.add(Job(**values))
            created += 1
            continue
        changed = any(getattr(job, key) != values[key] for key in review_fields)
        accessibility_changed = job.accessibility_details != values["accessibility_details"]
        for key, value in values.items():
            if key not in {"approved", "accessibility_verified", "accessibility_evidence", "owner_id"}:
                setattr(job, key, value)
        if changed:
            job.approved = False
            if accessibility_changed:
                job.accessibility_verified = False
                job.accessibility_evidence = None
            updated += 1
        else:
            unchanged += 1
    db.session.commit()
    return {"created": created, "updated": updated, "unchanged": unchanged}
